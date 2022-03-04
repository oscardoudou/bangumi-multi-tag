def crawler_task(url):
    # http request should started from 3 different machines each with an unique ip and account
    webpage = http_request.download(url)
    # we store the downloaded page in different place than crawler machine, s3 or my NAS
    distributed_file_system.save(url, webpage)
        
    for next_url in extract_urls(webpage):
        # since each crawler would update the database, and there is only one source of truth for whether url is downloaded/or last time downloaded
        # so there wouldn't be a scenario we repeatedly download a page from different crawler
        if not database.exists(next_url):
            #insert first then add task to queue, to avoid the scenario when two crawlers happen to deal with same next_url shared by 2 different webpages
            # that add_task for same url twice, do insert first so it doesn't have to wait add_task() step to be executed then start inserting, which reduce
            # probability that adding task for same url twice by reduce the gap between exist and insert operation to make 2 steps more atomic step as a whoel
            database.insert(next_url)
            message_queue.add_task('crawler_task', next_url)
    
