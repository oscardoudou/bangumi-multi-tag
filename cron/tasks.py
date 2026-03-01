import logging
import time
from celery import shared_task
from scrapy import signals
from twisted.internet import reactor
from django.utils import timezone
from datetime import timedelta

from cron.monitor.spider import Spider as MonitorSpider
from cron.usercollection.spider import UserCollectionSpider
from cron.services import CronService
from scrapy.signalmanager import dispatcher
from subjects.models import Subject
from oauth.models import UserOauthToken
from oauth.services import OAuthTokenService
from django.conf import settings

logger = logging.getLogger(__name__)

@shared_task(bind=True, routing_key='usercollection', time_limit=60)
def collection_task(self, user_id, subject_type, status):
    """ 
    Celery task to scrape user collection data for a specific user, subject type, and status.
    
    Args:
        self: Task instance (from bind=True)
        user_id (str): User ID to scrape collections for
        subject_type (int): Subject type (1=Book, 2=Anime, 3=Music, 4=Game, 6=Real)
        status (int): Collection status (1=想看, 2=看过, 3=在看, 4=搁置, 5=抛弃)
    
    Returns:
        dict: Summary of the task execution
    """
    start_time = time.time()
    task_id = self.request.id
    logger.info(f'[TASK_START] collection_task[{task_id}] for user {user_id}, subject_type {subject_type}, status {status}')

    from cron.usercollection.spider import runner
    d = runner.crawl(UserCollectionSpider, user_id=user_id, subject_type=subject_type, status=status)
    d.addBoth(lambda _: reactor.stop())
    reactor.run()
    
    elapsed_time = time.time() - start_time
    logger.info(f'[TASK_SUCCESS] collection_task[{task_id}] completed in {elapsed_time:.2f}s for user {user_id}, subject_type {subject_type}, status {status}')
    return user_id


@shared_task(routing_key='update', time_limit=5)
def update_task(subject_id, nsfw):
    # from cron.update import process
    # process.crawl(Spider, subject=subject_id)
    # process.start()
    # process.stop()
    from cron.update.spider import runner
    from cron.update.spider import Spider as UpdateSpider
    d = runner.crawl(UpdateSpider, subject=subject_id, nsfw=nsfw)
    d.addBoth(lambda _: reactor.stop())
    reactor.run()
    return subject_id


@shared_task(routing_key='default', time_limit=5)
def monitor_task(page_id=None):
    results = []
    def crawler_results(signal, sender, item, response, spider):
        results.append(item)
    dispatcher.connect(crawler_results, signal=signals.item_scraped)
    from cron.monitor.spider import runner
    d = runner.crawl(MonitorSpider, page_id=page_id)
    d.addBoth(lambda _: reactor.stop())
    reactor.run()
    subs_to_be_updated = results[0]
    # convert list of string to list of int for later set oeperation
    subs_to_be_updated = set(int(sub) for sub in subs_to_be_updated)

    existing_subs = Subject.objects.filter(id__in=subs_to_be_updated).values('id', 'nsfw')
    existing_sub_ids = set()
    nsfw_sub_ids = set()
    for sub in existing_subs:
        # None or false won't be picked up here
        if sub['nsfw']:
            nsfw_sub_ids.add(sub['id'])
        existing_sub_ids.add(sub['id'])
    non_existing_sub_ids = subs_to_be_updated ^ existing_sub_ids

    for sub in non_existing_sub_ids:
        if CronService.is_subject_nsfw(sub):
            nsfw_sub_ids.add(sub)

    # non_nsfw_sub_ids = subs_to_be_updated ^ nsfw_sub_ids
    #
    # for sub in non_nsfw_sub_ids:
    #     update_task.delay(sub, False)

    logger.info('nsfw_sub_ids: {}'.format(nsfw_sub_ids))
    for sub in nsfw_sub_ids:
        logger.debug('update_task.delay({})'.format(sub))
        update_task.delay(sub, True)
    return nsfw_sub_ids


@shared_task(routing_key='token-refresh', bind=True, max_retries=3)
def refresh_oauth_token_task(self, token_id):
    """
    Refresh a single OAuth token.
    
    Args:
        token_id (int): ID of the UserOauthToken to refresh
    
    Returns:
        dict: Result of the refresh operation
    """
    try:
        token = UserOauthToken.objects.get(id=token_id)
        logger.info(f'Refreshing token for user {token.bgm_user_id}')
        
        refreshed_token = OAuthTokenService.refresh_token(token)
        
        logger.info(f'Successfully refreshed token for user {token.bgm_user_id}, new expiry: {refreshed_token.expires_at}')
        return {
            'success': True,
            'bgm_user_id': token.bgm_user_id,
            'new_expires_at': refreshed_token.expires_at.isoformat()
        }
        
    except UserOauthToken.DoesNotExist:
        logger.error(f'Token with id {token_id} not found')
        return {'success': False, 'error': 'Token not found'}
        
    except Exception as exc:
        logger.error(f'Failed to refresh token {token_id}: {str(exc)}')
        # Retry with exponential backoff: 1 hour, 2 hours, 4 hours
        countdown = 3600 * (2 ** self.request.retries)
        raise self.retry(exc=exc, countdown=countdown)


@shared_task(routing_key='default')
def check_and_schedule_token_refreshes():
    """
    Daily task to find tokens expiring soon and schedule refresh tasks.
    
    This task runs daily via Celery Beat and finds tokens that will expire
    within the configured advance period, then schedules individual refresh
    tasks with staggered delays.
    
    Returns:
        dict: Summary of scheduled refreshes
    """
    advance_hours = settings.TOKEN_REFRESH_ADVANCE_HOURS
    delay_seconds = settings.TOKEN_REFRESH_DELAY_SECONDS
    
    # Find tokens expiring within the advance period
    cutoff_time = timezone.now() + timedelta(hours=advance_hours)
    expiring_tokens = UserOauthToken.objects.filter(
        expires_at__lte=cutoff_time,
        expires_at__gt=timezone.now()  # Not already expired
    ).order_by('expires_at')
    
    logger.info(f'Found {expiring_tokens.count()} tokens expiring within {advance_hours} hours')
    
    scheduled_count = 0
    for i, token in enumerate(expiring_tokens):
        try:
            # Schedule refresh task with staggered delay
            refresh_oauth_token_task.apply_async(
                args=[token.id],
                countdown=i * delay_seconds
            )
            scheduled_count += 1
            logger.info(f'Scheduled refresh for user {token.bgm_user_id} in {i * delay_seconds} seconds')
            
        except Exception as exc:
            logger.error(f'Failed to schedule refresh for user {token.bgm_user_id}: {str(exc)}')
    
    result = {
        'total_tokens_checked': expiring_tokens.count(),
        'refresh_tasks_scheduled': scheduled_count,
        'advance_hours': advance_hours,
        'delay_seconds': delay_seconds
    }
    
    logger.info(f'Token refresh scheduling complete: {result}')
    return result


@shared_task(routing_key='sync', time_limit=600)
def sync_user_collections_task(user_id, subject_types=None):
    """
    Trigger collection scraping for specified subject types and all statuses for a user.
    
    Args:
        user_id (int): Bangumi user ID to sync collections for
        subject_types (list, optional): List of subject types to sync. 
            Defaults to [1, 2, 4] (Book, Anime, Game) if not provided.
            Subject types: 1=Book, 2=Anime, 3=Music, 4=Game, 6=Real
    
    Returns:
        dict: Summary of queued tasks
    """
    # Default to Book, Anime, Game if not specified
    if subject_types is None:
        subject_types = [1, 2, 4]  # Book, Anime, Game
    
    # Ensure subject_types is a list (handle single value case)
    if not isinstance(subject_types, list):
        subject_types = [subject_types]
    
    logger.info(f'Starting collection sync for user {user_id} with subject types: {subject_types}')
    
    collection_statuses = [1, 2, 3, 4, 5]  # 想看, 看过, 在看, 搁置, 抛弃
    
    queued_tasks = []
    for subject_type in subject_types:
        for status in collection_statuses:
            task = collection_task.delay(user_id, subject_type, status)
            queued_tasks.append({
                'task_id': task.id,
                'subject_type': subject_type,
                'status': status
            })
            logger.info(f'Queued collection_task for user {user_id}, type {subject_type}, status {status}')
    
    result = {
        'user_id': user_id,
        'subject_types': subject_types,
        'total_tasks_queued': len(queued_tasks),
        'tasks': queued_tasks
    }
    
    logger.info(f'Collection sync complete for user {user_id}: {len(queued_tasks)} tasks queued for {len(subject_types)} subject type(s)')
    return result




@shared_task(routing_key='update', time_limit=60)
def process_user_collection_task(item_data):
    """
    Process a user collection item (assumes subject already exists).
    currently only used when encountering subject not found error in usercollection pipeline/when process usercollection item
    basically does same as process_user_collection in usercollection pipeline, 
    just wrap it in a task so it can wait 10s after subject is created by update_task
    Args:
        item_data (dict): The collection item data
    """
    from cron.usercollection.pipelines import UserCollectionPipeline
    
    subject_id = item_data['subject_id']
    
    # Process the collection item
    pipeline = UserCollectionPipeline()
    pipeline.process_user_collection(item_data)
    logger.info(f"Successfully processed collection item for subject {subject_id}")
    
    return subject_id