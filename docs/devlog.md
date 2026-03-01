目录页爬虫
=======

## Architecture diagram

For portfolio/interview walkthrough, see the repository root [`README.md`](../README.md).

- [X] save index object to json file  
- [X] crawled important data from subject page
- [X] django backend for subject and tag
- [X] minimal front end with react
- [X] remove FXXX uncessary CSS
- [X] html format make it not ugly
- [X] get name_cn for each subject
- [X] get picture url for each subject
- [X] pagination section basic
### frontend
- [X] make trivial link working properly or redirect to bgm
- [ ] pagination input on enter key not working
- [ ] add frontend dev steps to devlog
- [ ] refactor front end(split into multiple components, reusable template)
- [ ] tag_cloud on the side(reapply same tag cause error, grey out applied tags)
- [X] sorting on options 
- [ ] what to render on empty search result
- [ ] search bar with current tags prepoluated
- [X] focus when select a ordering
- [ ] double click reverse ordering
- [X] dark theme css
### backend
- [X] add sort option for api
- [ ] check duplicate tags in url in case manual input in url
- [ ] empty tags search if year present
- [ ] probably shouldn't return extra applied property along with tag_cloud 
- [X] add unit test
- [X] year tag sorting result is inaccurate due wrongly tagged subjects, required query against subject meta data instead of tag
### ops
- [X] django with gunicorn config
- [X] collect static file for django api page
- [X] install nginx
- [X] support https so url could redirect to bgm
### Prerequisite
Download latest archive data
```shell
create table subject (j jsonb)
# linux could omit -i option
sed -i.bak -E 's/\\u0000//g' subject.jsonlines
```
```postgresql
\copy subject from subject.jsonlines  csv quote e'\x01' delimiter e'\x02';
-- create actual multi column subjects table
create table subjects(id integer primary key, name varchar, name_cn varchar, info_box text, platform integer, summary text, nsfw boolean);
-- dump to new subjects table from single column subject table
insert into subjects 
select id, name, name_cn, infobox, platform, summary, nsfw from subject, jsonb_to_record(j) 
    as (id int, name varchar, name_cn varchar, infobox text, platform int, summary text, nsfw boolean);
```

### Usage
```shell
export COOKIE=YOUR_COOKIE
export POSTGRES_HOST=YOUR_HOST
export POSTGRES_PORT=YOUR_PORT
export POSTGRES_USER=YOUR_USER
export POSTGRES_PASSWORD=YOUR_PASSWORD
export POSTGRES_DATABASE=YOUR_DATABASE
```
Cookie is required to crawl NSFW items.   
Database credential is required as url to be crawled are generated
from archived data in `subjects` table
```shell
echo 'export COOKIE=YOUR_COOKIE' > .env
. .env
```
Crawl the items to csv 
```shell
scrapy crawl [index|subject]
```
Boostrap the items corresponding model table by parsing csv
```shell
cd dbscripts
python subject_tag_record.py
```
add name column(null=true) and migrate the change
```shell
./manage.py makemigrations subjects
./manage.py migrate subjects
```
 update entire subject model tabel with archived data based on id join
```postgresql
update subjects_subject ss
set name = s.name
from subjects s
where ss.id = s.id;
```
rogue coder
```postgresql
truncate tags_tag RESTART IDENTITY CASCADE;
truncate subjects_subject RESTART IDENTITY CASCADE;
truncate subjects_marking RESTART IDENTITY CASCADE;
```

### Run locally
```bash
bash provision.sh
git clone REPO_LINK
./manage.py migrate
cd dbscripts
python subject_tag_record.py
./manage.py runserver 0.0.0.0:80
```

```python
# flip the sql called by PostgresClient to grab different type of subject
cursor = PostgresClient().execute('select id from subjects where not nsfw order by id')
```

### Gunicorn
```bash
# Gunicorn can't find static file like django runserver does   
# set static files' collect destination in settings.py
STATIC_ROOT=static/ 
# STATICFILES_DIRS is used to include additional directories for collectstatic 
# to look for, since we are using react, this should keep referencing react build
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'frontend/build/static')]
# extract static files(both react and DRF) to STATIC_ROOT
./manage.py collectstatic
# ignore all folder under static/ in source control
gunicorn bgm.wsgi 
```

### Nginx
#### local
install nginx 
```bash
systemctl status nginx
sudo vi /etc/nginx/sites-available/domain.com
```
nginx config domain.com on vagrant
vagrant ip on private newtork: 192.168.33.10
```
server {
  charset utf-8;
  listen 80;
  server_name 192.168.33.10; 

  location /static {
    alias /vagrant/static;
  }

  location /media {
    alias /vagrant/media;
  }
  location / {
    proxy_set_header Host $host;
    proxy_pass http://192.168.33.10:8000; 
  }
}
```
restart nginx to reflect changes
```bash
sudo ln -s /etc/nginx/sites-available/domain.com /etc/nginx/sites-enabled
sudo systemctl restart nginx
# start gunicorn, now static files is served via nginx rather than gunicorn
# website should be available at http://192.168.33.10/book/tag 
gunicorn --bind 192.168.33.10:8000 bgm.wsgi:application
```
#### server
```
server {
  charset utf-8;
  listen 80;
  server_name cityhunter.me www.cityhunter.me;

  location /static {
    alias /home/yz/django/bangumi-multi-tag/static;
  }

  location /media {
    alias /home/yz/django/bangumi-multi-tag/media;
  }
  location / {
    proxy_set_header Host $host;
    proxy_pass http://cityhunter.me:8000; 
  }
}

```
```shell
sudo ln -s /etc/nginx/sites-available/cityhunter.me /etc/nginx/sites-enabled
sudo  systemctl restart nginx
gunicorn --bind cityhunter.me:8000 bgm.wsgi:application
```

### https
#### local without integrated with nginx
[require django_extension](https://timonweb.com/django/https-django-development-server-ssl-certificate/)
```shell
./manage.py runserver_plus 0.0.0.0:8000 --cert-file cert.pem --key-file key.pem
```
#### local with nginx and gunicorn
```shell
cp /vagrant/key.pem /etc/nginx/conf.d
cp /vagrant/cert.pem /etc/nginx/conf.d
```
```text
server {
  charset utf-8;
  listen       443  default ssl;
  ssl on;
  ssl_certificate     /etc/nginx/conf.d/cert.pem;
  ssl_certificate_key /etc/nginx/conf.d/key.pem;
  server_name 192.168.33.10;  # 改成你的 IP

  location /static {
    alias /vagrant/static;
  }

  location /media {
    alias /vagrant/media;
  }
  location / {
    proxy_set_header Host $host;
    proxy_pass http://192.168.33.10:8000;  # 改成你的 IP
  }
}
server {
    if ($host = 192.168.33.10) {
        return 301 https://$host$request_uri;
    } # managed by Certbot

  listen 80;
  server_name 192.168.33.10;
    return 404; # managed by Certbot

}
```
```shell
gunicorn --bind 192.168.33.10:8000 bgm.wsgi:application
```

#### server
[use certbot to communicate with Let's Encrypted server to request a certificate for your domain](https://www.digitalocean.com/community/tutorials/how-to-secure-nginx-with-let-s-encrypt-on-ubuntu-18-04)
while below is auto-generated by certbot, keep it here as reference for local vagrant nginx conf 
```text
server {
  charset utf-8;
  server_name cityhunter.me www.cityhunter.me;

  location /static {
    alias /home/yz/django/bangumi-multi-tag/static;
  }

  location /media {
    alias /home/yz/django/bangumi-multi-tag/media;
  }
  location / {
    proxy_set_header Host $host;
    proxy_pass http://localhost:8000; 
  }

    listen 443 ssl; # managed by Certbot
    ssl_certificate /etc/letsencrypt/live/cityhunter.me/fullchain.pem; # managed by Certbot
    ssl_certificate_key /etc/letsencrypt/live/cityhunter.me/privkey.pem; # managed by Certbot
    include /etc/letsencrypt/options-ssl-nginx.conf; # managed by Certbot
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem; # managed by Certbot


}
server {
    if ($host = www.cityhunter.me) {
        return 301 https://$host$request_uri;
    } # managed by Certbot


    if ($host = cityhunter.me) {
        return 301 https://$host$request_uri;
    } # managed by Certbot


  listen 80;
  server_name cityhunter.me www.cityhunter.me;
    return 404; # managed by Certbot




}
```
```shell
gunicorn --bind localhost:8000 bgm.wsgi:application
```

### frontend build
```shell
cd frontend/
npm run build
cd ..
./manage.py collectstatic
```


## cron
should write to files, currently both FEEDS and ITEM_PIPELINS take effect  
ideally should do one more thing than BangumiScraperPipeline, namely update DB

migrate subject(marking) schema change

append following to end of cron/update.py then 
```python
process.crawl(Spider, subject=12345)
process.start()
```
```shell
python cron/update/spider.py 
```
should see db refreshed with latest data on bangumi
notice old data would persist
```postgresql
select t.name, m.count 
from subjects_marking m, tags_tag t 
where subject_id = 12345 and m.tag_id = t.id;
```
### update_task
#### prereq
```shell
# start celery worker
celery -A bgm worker -l INFO
```

start a django shell, mimic an update
`./manage.py shell`
```
from cron.tasks import update_task
# do whatever tag update on sub1, sub2 on bangumi
update_task.delay(sub1)
update_task.delay(sub2)
```
should expect tag and subject data updated accordingly

### monitor
1. get some timeline raw html to play with  
this also strip unnecessary html element before timeline section, which
helps when using `qlmanage` to preview multipes snapshot(back and forth) on mac   
`./get_real_timeline.sh`

2. preview the timeline snapshots  
`qlmanage -p timeline_{1..3}.html`

3. mimic montior with sleep  
run monitor which output subs_to_be_update, verify the set by manually check the
subject supposed to be updated between the snapshots  
`for i in {1..3}; do python cron/monitor/spider.py $i; sleep 60; done`

4. verify subs_to_be_update  
`tail -f debug.log`  
pay attention to log prefixed with **pipelines.fanout_update_task:**  
comapre it with counterpart from snapshot (1min) before and (1min)after  
use sth like below to get the stat of the subject from a snapshot to help verify  
```shell
echo 'VERTICAL_EXTRACTED_LOG'| awk -F':' '{print $NF}' | sed -E 's/^.*\[(.*)\]$/\1/g'  | tr ',' '\n' | sed 's/^ *//g'  | sed "s/'//g"  
```
5. unit test  
pick some snapshots that failed the manual verification, turn them into test case
by wrangling extracted log ^ and restore the log back to dict  
run the test and fix update.py until test passed  
`./manage.py test cron.monitor.tests.PipelineTest.test_fanout_update_task`  
For now I tweaked the actual data, so it could pass the test.  
Some concerns are documented in test as well.


### monitor_task
monitor_task will run update_task async, with monitor_task queue in
default queue,  while update_task queued in a designated queue: update   
To control the amount of subject update during test, limit each html
to only 3 events only, so overall, process should update ~5 subject.
kick off celery worker, default concurrence is same as cpu #(1)
```bash
celery -A bgm worker -l INFO
```
```python
from time import sleep
from cron.tasks import monitor_task
for i in range(41,44):
    monitor_task.delay(i)
    sleep(60)
    
```
enable port forwarding on localhost for flower web, or simply go to vagrant_ip:flower_port
```postgresql
celery -A bgm flower 
```
see task failed in both celery log and flower web(more clear as it shows param of tasks) 
due to exceed timelimit

### Update July 8th
recap monitor and update task by basically reproduce what `cron` section documented   

fix vagrant netwokring issue by adding nameserver 
`/etc/resolvconf/resolv.conf.d/head`
### avoid too many update_task
first of all, subject only comes from 时间线| 收藏 

`url = 'https://bangumi.tv/timeline?type=subject'`

which should have ~10 timeline 收藏 events/ min

average ~15 subject/ min

which means 1 crawl for monitor_task 15 crawl for update_task

each update task(have ~5 sql)

if we decide to update nsfw subject only

then we should have ~3 subject/min, so 4 crawl total vs 16 crawl

total sql 10-20 sql instead of sub 75~90 sql executed per min

but it requires to know which subject is nsfw from monitor_task result

1. add nsfw column to subjects_subject
2. migrate nsfw from subject to subjects_subject
3. Subject.objects.filter(id__in=[378159, 374400]).values('id', 'nsfw');
4. (subs_to_be_updated ^ existing_ids) ⇒ non_existing_ids
5. for id in non_existing_ids + nsfw_ids: call subject api, if nsfw update_task(id, nsfw=true) else skip;

introduce new env variable for api call: `NSFW_TOKEN`, required for celery 

task to be able to talk to bgm api  

caveat:  
currently it only update nsfw task, but some subject though indeed nsfw, but not marked as nsfw in bangumi_data dump(eg. 204432)   

schedule monitor_task run periodically  

`celery -A bgm worker -l INFO --beat`

#### todo:  
make update nsfw subject only or all subject switchable.   

it could be switcheable, but for runtime switcheable, Celery has to be restarted.

timeline_{41..43}.html is hard to integrated into test?      

for now has to uncomment the actual timeline url to adopt file url and disable CELERY_BEAT_SCHEDULE

unfortunately, uncomment both still won't make this test against 3 timeline.html into a unit test.   

Also the subject id in those html should be replaced with test database id, instead of actual ones.   


## celery dev service file
require a .system.env under /vagrant
```yaml
COOKIE=FROM_BROWSER_IF_RECALL_CORRECTLY
NSFW_TOKEN=https://next.bgm.tv/demo/access-token(https://bangumi.github.io/api/#/)
```

## naive cache tag prefix results
1. modify /list to get from redis cache, currently pass `cat` and `prefix` as well as queryset to service class method `get_cached_tags` (ideally only cat and prefix should be passed)
2. implement TagService to handle tag cache logic without pagination
3. check in redis helper methods for object to git that previously abandoned in temp/redis_helper.py, comment out those push related in both helper and service
4. the reason push related logic is commented is bc until tag could be fetch in page, invalidated cache doesn't make much sense. 
   
   As eventually new tag(the trigger of invalidating cache) will fill up the limited retrieval size(20 tags result for each prefix) 
5. add test for `get_cached_tags`
6. put event key into cache.py as well

## frontend sprint polish
1. better removable tag(add cross sign after and background )
2. unify search page link css
3. force href not jump to # 
4. dynamic page title
5. use className classNamePrefix to define dark theme

## How to Auth
### get authorization code
visit 'https://bgm.tv/oauth/authorize?client_id=bgm15205ecc1c26e8e09&response_type=code'.   
after user clicks Authorize, it will return an authorization code.

redirect to this link 
https://oscardoudou.github.io/?code=c49b7ce98124a93a13d53789d9b060a51f2b4161
you will use this Authorization code to get an access token,  
then replace authorized code in link below 
```bash
curl -X POST https://bgm.tv/oauth/access_token -d 'grant_type=authorization_code&client_id=bgm15205ecc1c26e8e09&client_secret=f3bcac286f0d843d6f7451f935af313d&code={AUTHORIZED_CODE}&redirect_uri=https://cityhunter.me/'
```

```bash
Yichis-MBP:docker yz(docker *)$ curl -X POST https://bgm.tv/oauth/access_token -d 'grant_type=authorization_code&client_id=bgm15205ecc1c26e8e09&client_secret=f3bcac286f0d843d6f7451f935af313d&code=c49b7ce98124a93a13d53789d9b060a51f2b4161&redirect_uri=https://oscardoudou.github.io/' | jq
{
  "access_token": "4a2e3df84daac59230c6b02e3005a343d4a0c5c6",
  "expires_in": 604800,
  "token_type": "Bearer",
  "scope": null,
  "user_id": 274591,
  "refresh_token": "c9a8096ed772f79642106c184a52ce682aa3fa60"
}

Yichis-MBP:docker yz(docker *)$ 
```
check access_token status
```shell
Yichis-MBP:docker yz(docker *)$ curl -X POST https://bgm.tv/oauth/token_status -d 'access_token=4a2e3df84daac59230c6b02e3005a343d4a0c5c6' | jq 
{
  "id": "2553121",
  "type": "0",
  "access_token": "4a2e3df84daac59230c6b02e3005a343d4a0c5c6",
  "client_id": "bgm15205ecc1c26e8e09",
  "user_id": 274591,
  "expires": 1729819541,
  "scope": null,
  "info": ""
}
```
![img_1.png](images/img_1.png)
![img.png](images/img.png)


extend token expiration
if I use access_token instead of refresh_token, got invalid refresh_token
```shell
$ curl -X POST https://bgm.tv/oauth/access_token -d 'grant_type=refresh_token&client_id=bgm15205ecc1c26e8e09&client_secret=f3bcac286f0d843d6f7451f935af313d&refresh_token=4a2e3df84daac59230c6b02e3005a343d4a0c5c6&redirect_uri=https://oscardoudou.github.io/'
{"error":"invalid_grant","error_description":"Invalid refresh token"}
```

use refresh_token
```shell
$ curl -X POST https://bgm.tv/oauth/access_token -d 'grant_type=refresh_token&client_id=bgm15205ecc1c26e8e09&client_secret=f3bcac286f0d843d6f7451f935af313d&refresh_token=c9a8096ed772f79642106c184a52ce682aa3fa60&redirect_uri=https://oscardoudou.github.io/' | jq
{
  "access_token": "c3587e36aa07ad474eab45d972fb002a6ff78eec",
  "expires_in": 604800,
  "token_type": "Bearer",
  "scope": null,
  "user_id": 274591,
  "refresh_token": "ac5cf95e29e849e27032ac180a636fa1aa2ceb2d"
}
```

![img_2.png](images/img_2.png)
and it seems the previous token is still valid. 

can you request another token with the refresh_token when you original token is already expired?  
looks like you could?
```shell
 curl -X POST https://bgm.tv/oauth/access_token -d 'grant_type=refresh_token&client_id=bgm15205ecc1c26e8e09&client_secret=f3bcac286f0d843d6f7451f935af313d&refresh_token=ac5cf95e29e849e27032ac180a636fa1aa2ceb2d&redirect_uri=https://oscardoudou.github.io/'  | jq
{  
  "access_token": "97b30a34f331c92785a3661e66245b5198de0ccc",
  "expires_in": 604800,
  "token_type": "Bearer",
  "scope": null,
  "user_id": 274591,
  "refresh_token": "993524ebee1c3dc0fcdc72cbbb5874694b86fe18"
}
```

#### experiment: 
1. first try access token acquired on Oct 18th(when we commit how to auth part of README).  
```shell
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# export NSFW_TOKEN=c3587e36aa07ad474eab45d972fb002a6ff78eec
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# ./manage.py shell
Python 3.6.9 (default, Mar 10 2023, 16:46:00) 
[GCC 8.4.0] on linux
Type "help", "copyright", "credits" or "license" for more information.
(InteractiveConsole)
>>> from cron.tasks import monitor_task
>>> monitor_task.delay(1)
<AsyncResult: f1c4464e-f980-4ef7-871a-49004454192e>
>>> import os
>>> print(os.getenv('NSFW_TOKEN'))
c3587e36aa07ad474eab45d972fb002a6ff78eec
>>> 
now exiting InteractiveConsole...
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# echo $NSFW_TOKEN
c3587e36aa07ad474eab45d972fb002a6ff78eec
```
got this typical error due to missing nsfw key in api response.
```shell
    logger.info('Cron service api response: {}'.format(response.json()['nsfw']))
KeyError: 'nsfw'
```
2. then tried with refresh token directly
```
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# export NSFW_TOKEN=ac5cf95e29e849e27032ac180a636fa1aa2ceb2d
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# ./manage.py shell
Python 3.6.9 (default, Mar 10 2023, 16:46:00) 
[GCC 8.4.0] on linux
Type "help", "copyright", "credits" or "license" for more information.
(InteractiveConsole)
>>> from cron.tasks import monitor_task
>>> monitor_task.delay(1)
<AsyncResult: 5583ded2-eedd-481f-ad7c-b7be506bb1aa>
>>> 
now exiting InteractiveConsole...
```
same error we got in app.log.   
Finally use the new token, which I got by calling https://bgm.tv/oauth/access_token with `grant_type` as `refresh_token`
```shell
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# export NSFW_TOKEN=97b30a34f331c92785a3661e66245b5198de0ccc
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# ./manage.py shell
Python 3.6.9 (default, Mar 10 2023, 16:46:00) 
[GCC 8.4.0] on linux
Type "help", "copyright", "credits" or "license" for more information.
(InteractiveConsole)
>>> from cron.tasks import monitor_task
>>> monitor_task.delay(1)
<AsyncResult: f7f728d6-cbd2-4ddd-9aca-63e449843f72>
>>> import os; print(os.getenv('NSFW_TOKEN'))
97b30a34f331c92785a3661e66245b5198de0ccc
>>> 
```
this time monitor task run finished without any error.  

so it looks like, below is not necessary as long as you kept the refresh token from last time?  
~~or it has to be requested before the original expiration time?~~ 

#### Summary of How to Auth
1.visit 'https://bgm.tv/oauth/authorize?client_id=bgm15205ecc1c26e8e09&response_type=code'.   
after user clicks Authorize, it will return an authorization code.
2. get auth token by providing authorzation_code 
```shell
curl -X POST https://bgm.tv/oauth/access_token -d 'grant_type=authorization_code&client_id=bgm15205ecc1c26e8e09&client_secret=f3bcac286f0d843d6f7451f935af313d&code=[AUTHORIZATION_CODE]&redirect_uri=https://oscardoudou.github.io/'
```
3. get auth token by providing refresh_token
```shell
 curl -X POST https://bgm.tv/oauth/access_token -d 'grant_type=refresh_token&client_id=bgm15205ecc1c26e8e09&client_secret=f3bcac286f0d843d6f7451f935af313d&refresh_token=[REFRESH_TOKEN]&redirect_uri=https://oscardoudou.github.io/' 
```

both step 2 & 3 should return things like this.
```
{  
  "access_token": "97b30a34f331c92785a3661e66245b5198de0ccc",
  "expires_in": 604800,
  "token_type": "Bearer",
  "scope": null,
  "user_id": 274591,
  "refresh_token": "993524ebee1c3dc0fcdc72cbbb5874694b86fe18"
}
```
celery service need to restart `systemctl restart celery` in order for new NSFW_TOKEN in .systemd.env to take affect. 


### debug in container
1. log in to backend container
   ```shell
   $ docker exec -it docker-bgm-backend-1 /bin/bash
   root@d18adeafc2be:/usr/local/bangumi-multi-tag# 
   ```
2. switch to correct python venv and install missing dependency
   ```shell
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   #
   pip install --upgrade pip setuptools wheel
   pip install setuptools-rust
   #
   pip install -r requirements.txt
   ```

3. export environemnt variable
   ```shell
   export COOKIE='chii_sec_id=LznZEfmqlp01kyeuEhwq8A8jzbEUc8orWnRg95Y; chii_theme=light; _ga=GA1.1.1855657623.1724786206; __utmc=1; __utmz=1.1727711018.3.2.utmcsr=cse.google.com|utmccn=(referral)|utmcmd=referral|utmcct=/; __utma=1.644317480.1724786206.1728564100.1728593838.9; chii_sid=4Vy2u2; __utmt=1; chii_cookietime=0; chii_auth=l%2Fl%2FDDIaDLmrv%2BPIOBOLVI2EENfTniQZxQVGdRlTafJb%2FiJ9iYciKyo9rIukTkAiayQM2JVda3FxbRkGMm8ODAQBl8A8xdQkq%2FJI; __utmb=1.16.10.1728593838; _ga_1109JLGMHN=GS1.1.1728593838.9.1.1728594999.0.0.0'
   ```
   (optional if debug update_task)
   ```shell
   (venv) root@d18adeafc2be:/usr/local/bangumi-multi-tag# export NSFW_TOKEN='bb2382852a1a046f12f0ba9290306557acdb708d'
   ```   
4. start celery
   ```shell
   (venv) root@d18adeafc2be:/usr/local/bangumi-multi-tag# celery -A bgm worker -l INFO
   ```

5. start a django shell
   ```shell
   (venv) root@d18adeafc2be:/usr/local/bangumi-multi-tag# ./manage.py shell
   Python 3.6.9 (default, Mar 10 2023, 16:46:00) 
   [GCC 8.4.0] on linux
   Type "help", "copyright", "credits" or "license" for more information.
   (InteractiveConsole)
   ```
   
6. import necessary code  
   
   update_task
   ```shell
   >>> from cron.tasks import update_task
   ```
   monitor_task
   ```shell
   >>> from time import sleep
   >>> from cron.tasks import monitor_task
   ```
7. run one off task in django shel, inspect app.log at 

   ```shell
   root@d18adeafc2be:/home/yz/django/bangumi-multi-tag# ls
   app.log
   ```
   

### venv on mac
download 3.6 mac install package, python3.6 would be executable
```
python3.6 -m venv venv3.6
source venv3.6/bin/activate
python -V

python -V
cd bangumi_scraper/

pip install -r ../requirements.txt 
scrapy crawl subject
cd ../venv3.6/
source bin/activate
```

### redis
```shell
$ docker exec -it docker-redis-1 /bin/bash
root@f55092c0b7f3:/data# redis-cli -h bgm-redis -p 6379 -n 2
root@f55092c0b7f3:/data# exit
```

## bulk update   
run this on server
to dry run with one subject for each month, set `DRY_RUN = True`, then run
```
nohup python bangumi_subjects_fetcher.py > fetcher.log 2>&1 &
```
verify log   
```
yz@ubuntu-s-1vcpu-1gb-sfo3-01:~/django/bangumi-multi-tag$ tail -f /home/yz/django/bangumi-multi-tag/app.log 
```

## chore task(manually)
see notion page `[bgm] chore task and server fix`

## Frontend/Backend Architecture

### Overview
The application follows a modern frontend/backend separation:
- Frontend: React SPA with client-side routing
- Backend: Django REST API
- Nginx: Static file serving and API routing

### Request Flow
1. Static files (HTML, JS, CSS) are served directly by Nginx
2. API requests are proxied to the Django backend
3. React Router handles client-side routing
4. Django focuses on API and business logic

### Development
- Frontend development: `cd frontend && npm start`
- Backend development: `./manage.py runserver`
- Production: Uses Docker with Nginx for static files and Gunicorn for Django

### Deployment
The application uses Docker Compose to manage three main services:
- Frontend: React application
- Backend: Django API
- Nginx: Static file serving and routing

See `docker/backend/README.md` for detailed architecture information.

## COOKIE
instead of just getting cookie using document.cookie, copy the actual cookie used when request made to an nsfw subject on bangumi.tv site.

## .env
on local dev
```
export COOKIE='chii_sec_id=b0oqZYYoqKEzgBu5rAkait4Kc8tGRF6rBUkfYzk; _ga=GA1.1.536771561.1755048119; chii_cookietime=2592000; __utmc=1; __utma=1.765775667.1755048119.1758938268.1759107377.9; __utmz=1.1759107377.9.9.utmcsr=google|utmccn=(organic)|utmcmd=organic|utmctr=(not%20provided); chii_auth=ULS%2FIOHQmGdKfav2Z3V3NMh10i9MHJhFqoLsVHFFF%2FKOTdp1pa4EBFtCS8iy09CLR8ZW1d1xzxnJw3rU50q%2FYq20GMJa59Xsafmy; chii_theme=dark; chii_sid=HIukk5; _ga_1109JLGMHN=GS2.1.s1761269064$o39$g1$t1761274318$j52$l0$h0'
export DB_HOST=host.docker.internal
export DOMAIN_ADDRESS=db52e4b6f97d.ngrok-free.app
```

### ngrok setup for local development
To expose your local server via ngrok 

**First-time setup (authentication):**
1. Sign up/login at https://dashboard.ngrok.com
2. Get your authtoken from https://dashboard.ngrok.com/get-started/your-authtoken
3. Configure ngrok with your authtoken:
```bash
ngrok config add-authtoken <your-authtoken>
```

**Starting ngrok:**
```bash
ngrok http https://localhost:443
```

```bash
ngrok http 443
```

After starting ngrok, copy the forwarding URL (e.g., `https://92d13a83d559.ngrok-free.app`) and set it as `DOMAIN_ADDRESS`:
```bash
export DOMAIN_ADDRESS=92d13a83d559.ngrok-free.app
```

on server
```
export BACKEND_IMAGE=ychz/backend:latest
export FRONTEND_IMAGE=ychz/frontend:latest
export NGINX_IMAGE=ychz/nginx-custom:latest
export DB_HOST=172.19.0.1
export DOMAIN_ADDRESS=188.166.250.138
export COOKIE='chii_sec_id=b0oqZYYoqKEzgBu5rAkait4Kc8tGRF6rBUkfYzk; _ga=GA1.1.536771561.1755048119; chii_cookietime=2592000; __utmc=1; __utma=1.765775667.1755048119.1758938268.1759107377.9; __utmz=1.1759107377.9.9.utmcsr=google|utmccn=(organic)|utmcmd=organic|utmctr=(not%20provided); chii_auth=ULS%2FIOHQmGdKfav2Z3V3NMh10i9MHJhFqoLsVHFFF%2FKOTdp1pa4EBFtCS8iy09CLR8ZW1d1xzxnJw3rU50q%2FYq20GMJa59Xsafmy; chii_theme=dark; chii_sid=HIukk5; _ga_1109JLGMHN=GS2.1.s1761269064$o39$g1$t1761274318$j52$l0$h0'
```

### local dev env setup
#### local dev machine   
```
brew services start postgresql@14
```

create bgm database on mac
```shell
psql -U yz -d postgres << EOF 
    CREATE USER vagrant PASSWORD 'yourpassword';
    CREATE DATABASE bgm;
EOF
```
transfer bgm_pg.bak from NAS thru afp mount

```shell
psql -d bgm < bgm_pg.bak
``` 
#### docker prereq
```
brew install --cask docker-desktop
```
```
docker pull ychz/frontend
docker pull ychz/nginx-custom
docker pull ychz/backend-base
```  
build from home in china, for docker to work, need to enable legacy build mode   
```
DOCKER_BUILDKIT=0 docker build -f docker/backend/Dockerfile -t backend .
```
env var, only let backend use local image/code   
```
$ cat .env 
#export BACKEND_IMAGE=ychz/backend:latest
export FRONTEND_IMAGE=ychz/frontend:latest
export NGINX_IMAGE=ychz/nginx-custom:latest
```
#### spin up container 
```
docker compose up -d
```

#### apply migration
apply db migration so db schema catch up
```bash
Yichis-Air:bangumi-multi-tag yz(feature/user-collection-update-optimize *)$ docker compose exec bgm-backend /bin/bash

root@afb62407cda3:/usr/local/bangumi-multi-tag# echo $POSTGRES_HOST
host.docker.internal

root@afb62407cda3:/usr/local/bangumi-multi-tag# ./manage.py showmigrations
```

```bash
tags
 [X] 0001_initial
 [X] 0002_auto_20220323_0234
 [X] 0003_auto_20220323_0323
 [X] 0004_auto_20220324_2201
 [X] 0005_auto_20220420_0350
usercollections
 [ ] 0001_initial
 [ ] 0002_auto_20250927_0436
 [ ] 0003_userprofile
root@afb62407cda3:/usr/local/bangumi-multi-tag# 
```

```bash
root@afb62407cda3:/usr/local/bangumi-multi-tag# ./manage.py migrate
```