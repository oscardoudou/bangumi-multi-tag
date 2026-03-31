## Docker
### backend
```
DOCKER_BUILDKIT=1 docker build -t backend --ssh default .
docker run -p 8888:8000 --name backend1 backend 
```
http://localhost:8888/api-root/ should be available without css
### frontend
```
DOCKER_BUILDKIT=1 docker build -t frontend --ssh default .
docker run -it -v /usr/local/frontend/build/static --name frontend1 frontend /bin/bash
```
### nginx
```
docker build . -t ychz/nginx 
docker run -d -p 8001:443 --volumes-from frontend1 --name nginx1 ychz/nginx
```
https://localhost:8001/ should be available without autocomplete
### notes
to avoid add ssh key to docker image, `DOCKER_BUILDKIT=1` `--ssh default` combo is used where cloning repo is required  
containers need to be spin up in order: backend -> frontend -> nginx    
as django settings.py need to reference container ip(172.17.0.2) in gunicorn startup command    
frontend volume is required by nginx for serving static files    

### troubleshoot
if build result in error or you want to check middle step  
docker build with `--no-cache --progress=plain`   
if you want to expose 3000 of frontend container use command below
```
docker run -it -p 30000:3000 -d -v /usr/local/frontend/build/static --name frontend1 frontend  /bin/bash
```
dont quit frontend shell after container started, as there is no CMD in Dockerfile, run without /bin/bash   
or normal exit would cause docker exit immediately. Ctrl + q  ctrl + p  
originally when https are not configured, nginx is started by 
```
docker run -d -p 8001:80 --volumes-from frontend1 --name nginx1 ychz/nginx
```
upon start frontend backend redis nginx all spin up, but search doesn't work. 

`FATAL:  role "vagrant" does not exist`
```shell
bgm=# \du vagrant
           List of roles
 Role name | Attributes | Member of 
-----------+------------+-----------

bgm=# create role vagrant;
CREATE ROLE

```

`django.db.utils.OperationalError: FATAL:  role "vagrant" is not permitted to log in`

```shell
bgm=# \du vagrant
            List of roles
 Role name |  Attributes  | Member of 
-----------+--------------+-----------
 vagrant   | Cannot login | {}

bgm=# ALTER ROLE "vagrant" WITH LOGIN
bgm-# 
bgm-# ;
ALTER ROLE
bgm=# \du vagrant
           List of roles
 Role name | Attributes | Member of 
-----------+------------+-----------
 vagrant   |            | {}

```

restore bgm database from server
```shell
sudo -u postgres pg_dump -d bgm > bgm_pg.bak
```

```shell
psql -U yz -d postgres << EOF 
    CREATE USER vagrant PASSWORD 'yourpassword';
    CREATE DATABASE bgm;
EOF
```
```shell
psql -d bgm < bgm_pg.bak
```

redis connection issue 
within backend container
```shell
    connection.connect()
  File "/usr/local/lib/python3.6/dist-packages/redis/connection.py", line 563, in connect
    raise ConnectionError(self._error_message(e))
redis.exceptions.ConnectionError: Error 111 connecting to 127.0.0.1:6379. Connection refused.
```
check bgm/settings.py inside backend container
```python
# Redis
# see provision.sh and requirments.txt
REDIS_HOST = '127.0.0.1'
REDIS_PORT = 6379
REDIS_DB = 0 if TESTING else 1
REDIS_KEY_EXPIRE_TIME = 86400 if not TESTING else 5  # 1 days in seconds
REDIS_EVENT_KEY_EXPIRE_TIME = 90
REDIS_LIST_SIZE_LIMIT = 100 if not TESTING else 4


# Celery
# Celery Configuration Options
# 使用下面的命令把 worker 进程（只执行异步任务的进程，可以在不同机器上）单独跑起来
#   celery -A bgm worker -l INFO
# notice we use a different redis instance 2 than cache instance
CELERY_BROKER_URL = 'redis://127.0.0.1:6379/2' if not TESTING else 'redis://127.0.0.1:6379/0'
CELERY_TIME_ZONE = 'UTC'
CELERY_TASK_ALWAYS_EAGER = TESTING
```
make sure the redis point is correct

```shell
root@516750cc456f:/usr/local/bangumi-multi-tag/bgm# sed -i 's/127.0.0.1/bgm-redis/' settings.py
```

restart gunicorn to reflect the bgm/settings.py changes?
```shell
root@516750cc456f:/usr/local/bangumi-multi-tag/bgm# ps ax |grep gunicorn
    1 ?        Ss     0:01 /usr/bin/python3 /usr/local/bin/gunicorn --bind 0.0.0.0:8000 bgm.wsgi:application
    9 ?        S      0:00 /usr/bin/python3 /usr/local/bin/gunicorn --bind 0.0.0.0:8000 bgm.wsgi:application
   10 ?        S      0:00 /usr/bin/python3 /usr/local/bin/gunicorn --bind 0.0.0.0:8000 bgm.wsgi:application
   13 ?        S      0:00 /usr/bin/python3 /usr/local/bin/gunicorn --bind 0.0.0.0:8000 bgm.wsgi:application
```

```shell
kill -HUP [MAIN PID]
```


## compose build
build  
```shell
DOCKER_BUILDKIT=1 docker build -t backend --ssh default -f docker/backend/Dockerfile .
cd docker/frontend/
DOCKER_BUILDKIT=1 docker build -t frontend --ssh default .
# after check the compose file, I don't think this image tagged as ychz/nginx is used
cd ../nginx/
docker build . -t ychz/nginx 
```

### prereq
bgm database present on host 

env var file must contain following
```
export DB_HOST=host.docker.internal
```
NSFW_TOKEN and COOKIE is optional if you don't run update and cron task

run  
```shell
docker compose up -d
```
Caveat   
notice in backend/Dockerfile last line, I compromise the binding IP, as I can't   
figure out the fixed ip of backend container, it sometimes is 172.29.X.X sometimes   
is 172.30.X.X .   

#### Frontend changes not reflected after `docker compose up -d`

The stack mounts a **named volume** `frontend_build` on both `bgm-frontend` and `bgm-nginx` at `/usr/local/frontend/build` (see `docker-compose.yml` in the repo root). Whatever is in that volume is what nginx serves; it **overrides** the same path inside a newly pulled or rebuilt frontend image.

`docker compose down` stops containers but **does not remove named volumes** unless you pass `-v`. So after you build or pull a new frontend image, the browser can still show an old UI until the volume is cleared or repopulated.

**Fix (pick one):**

- Remove the volume when tearing down: `docker compose down -v` then `docker compose up -d` (this drops **all** named volumes declared in that compose file—only use if that is acceptable).
- Or remove only the frontend build volume while the stack is down, e.g. `docker volume rm <project>_frontend_build`.

The `<project>` prefix is the Compose project name (defaults to the directory name where you run `compose`, or whatever you set with `COMPOSE_PROJECT_NAME` / `docker compose -p`). List candidates with `docker volume ls | grep frontend`.

The separate **frontend** repository’s GitHub Actions `manual.yml` removes `yz_frontend_build` on deploy when the project name there is `yz`; locally your volume name may differ—always confirm with `docker volume ls` before `docker volume rm`.

### debug in docker compose 
#### scrapy debug
search is working but spider is broken, if you spin up celery now, you will get same error I assume. 
`cannot import name 'ed25519'`
```shell
root@516750cc456f:/usr/local/bangumi-multi-tag# python -V
Python 3.6.9
root@516750cc456f:/usr/local/bangumi-multi-tag# scrapy crawl subject
Traceback (most recent call last):
  File "/usr/local/bin/scrapy", line 7, in <module>
    from scrapy.cmdline import execute
  File "/usr/local/lib/python3.6/dist-packages/OpenSSL/__init__.py", line 8, in <module>
    from OpenSSL import SSL, crypto
  File "/usr/local/lib/python3.6/dist-packages/OpenSSL/SSL.py", line 19, in <module>
    from OpenSSL.crypto import (
  File "/usr/local/lib/python3.6/dist-packages/OpenSSL/crypto.py", line 22, in <module>
    from cryptography.hazmat.primitives.asymmetric import (
ImportError: cannot import name 'ed25519'
root@516750cc456f:/usr/local/bangumi-multi-tag# 
```
this is likely due to pyopenssl version. use exact_requirements.txt derived from pip freeze should fix this.  

```shell
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# cat .env 
export COOKIE='chii_sec_id=LznZEfmqlp01kyeuEhwq8A8jzbEUc8orWnRg95Y; chii_theme=light; _ga=GA1.1.1855657623.1724786206; __utmc=1; __utmz=1.1727711018.3.2.utmcsr=cse.google.com|utmccn=(referral)|utmcmd=referral|utmcct=/; __utma=1.644317480.1724786206.1728564100.1728593838.9; chii_sid=4Vy2u2; __utmt=1; chii_cookietime=0; chii_auth=l%2Fl%2FDDIaDLmrv%2BPIOBOLVI2EENfTniQZxQVGdRlTafJb%2FiJ9iYciKyo9rIukTkAiayQM2JVda3FxbRkGMm8ODAQBl8A8xdQkq%2FJI; __utmb=1.16.10.1728593838; _ga_1109JLGMHN=GS1.1.1728593838.9.1.1728594999.0.0.0'
```

```shell
. .env
## make sure id in Subject spider is limited like below
scrapy crawl subject 
```

```python
class SubjectSpider(scrapy.Spider):
    name = 'subject'
    cookie = getCookie()

    def start_requests(self):
        urls = []
        for i in [346242]:
```

##### troubleshoting. 
1. make sure cookie not expired, it should still be able to crawl a non nsfw subject even expired.  
2. check if user-agent need to update.   

#### django & update_task
1. open a django shell

```shell
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# ./manage.py shell
Python 3.6.9 (default, Mar 10 2023, 16:46:00) 
[GCC 8.4.0] on linux
Type "help", "copyright", "credits" or "license" for more information.
(InteractiveConsole)
>>> from cron.tasks import update_task
>>> update_task.delay(192033, True)
<AsyncResult: a2f4d81c-b6a8-4c12-b165-d56a9331262a>
```

1 task returned for redis celery key

```shell
bgm-redis:6379[2]> keys *
1) "celery"
2) "_kombu.binding.celery"
bgm-redis:6379[2]> type celery
list
bgm-redis:6379[2]> lrange celery 0 -1
1) "{\"body\": \"W1sxOTIwMzMsIHRydWVdLCB7fSwgeyJjYWxsYmFja3MiOiBudWxsLCAiZXJyYmFja3MiOiBudWxsLCAiY2hhaW4iOiBudWxsLCAiY2hvcmQiOiBudWxsfV0=\", \"content-encoding\": \"utf-8\", \"content-type\": \"application/json\", \"headers\": {\"lang\": \"py\", \"task\": \"cron.tasks.update_task\", \"id\": \"a2f4d81c-b6a8-4c12-b165-d56a9331262a\", \"shadow\": null, \"eta\": null, \"expires\": null, \"group\": null, \"group_index\": null, \"retries\": 0, \"timelimit\": [5, null], \"root_id\": \"a2f4d81c-b6a8-4c12-b165-d56a9331262a\", \"parent_id\": null, \"argsrepr\": \"(192033, True)\", \"kwargsrepr\": \"{}\", \"origin\": \"gen272@dc206ab2eb44\"}, \"properties\": {\"correlation_id\": \"a2f4d81c-b6a8-4c12-b165-d56a9331262a\", \"reply_to\": \"ef6ec06e-820c-304e-a9aa-21c415dbce1a\", \"delivery_mode\": 2, \"delivery_info\": {\"exchange\": \"\", \"routing_key\": \"celery\"}, \"priority\": 0, \"body_encoding\": \"base64\", \"delivery_tag\": \"47e2ef26-46af-42a9-8d03-e42085de0d5a\"}}"
```

2. enqueue another task
```shell
<AsyncResult: a2f4d81c-b6a8-4c12-b165-d56a9331262a>
>>> update_task.delay(47888, True)
<AsyncResult: 5e5d74bd-b1dd-4100-9219-be02ae3853b2>
```

2 tasks returned for redis celery key
```shell
bgm-redis:6379[2]> lrange celery 0 -1
1) "{\"body\": \"W1s0Nzg4OCwgdHJ1ZV0sIHt9LCB7ImNhbGxiYWNrcyI6IG51bGwsICJlcnJiYWNrcyI6IG51bGwsICJjaGFpbiI6IG51bGwsICJjaG9yZCI6IG51bGx9XQ==\", \"content-encoding\": \"utf-8\", \"content-type\": \"application/json\", \"headers\": {\"lang\": \"py\", \"task\": \"cron.tasks.update_task\", \"id\": \"5e5d74bd-b1dd-4100-9219-be02ae3853b2\", \"shadow\": null, \"eta\": null, \"expires\": null, \"group\": null, \"group_index\": null, \"retries\": 0, \"timelimit\": [5, null], \"root_id\": \"5e5d74bd-b1dd-4100-9219-be02ae3853b2\", \"parent_id\": null, \"argsrepr\": \"(47888, True)\", \"kwargsrepr\": \"{}\", \"origin\": \"gen272@dc206ab2eb44\"}, \"properties\": {\"correlation_id\": \"5e5d74bd-b1dd-4100-9219-be02ae3853b2\", \"reply_to\": \"ef6ec06e-820c-304e-a9aa-21c415dbce1a\", \"delivery_mode\": 2, \"delivery_info\": {\"exchange\": \"\", \"routing_key\": \"celery\"}, \"priority\": 0, \"body_encoding\": \"base64\", \"delivery_tag\": \"b7d4221a-fae8-48e6-b75c-2378c58e4c10\"}}"
2) "{\"body\": \"W1sxOTIwMzMsIHRydWVdLCB7fSwgeyJjYWxsYmFja3MiOiBudWxsLCAiZXJyYmFja3MiOiBudWxsLCAiY2hhaW4iOiBudWxsLCAiY2hvcmQiOiBudWxsfV0=\", \"content-encoding\": \"utf-8\", \"content-type\": \"application/json\", \"headers\": {\"lang\": \"py\", \"task\": \"cron.tasks.update_task\", \"id\": \"a2f4d81c-b6a8-4c12-b165-d56a9331262a\", \"shadow\": null, \"eta\": null, \"expires\": null, \"group\": null, \"group_index\": null, \"retries\": 0, \"timelimit\": [5, null], \"root_id\": \"a2f4d81c-b6a8-4c12-b165-d56a9331262a\", \"parent_id\": null, \"argsrepr\": \"(192033, True)\", \"kwargsrepr\": \"{}\", \"origin\": \"gen272@dc206ab2eb44\"}, \"properties\": {\"correlation_id\": \"a2f4d81c-b6a8-4c12-b165-d56a9331262a\", \"reply_to\": \"ef6ec06e-820c-304e-a9aa-21c415dbce1a\", \"delivery_mode\": 2, \"delivery_info\": {\"exchange\": \"\", \"routing_key\": \"celery\"}, \"priority\": 0, \"body_encoding\": \"base64\", \"delivery_tag\": \"47e2ef26-46af-42a9-8d03-e42085de0d5a\"}}"
```

3. start celery worker
```
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# celery -A bgm worker -l INFO
Traceback (most recent call last):
  File "/usr/local/bin/celery", line 11, in <module>
    sys.exit(main())
  File "/usr/local/lib/python3.6/dist-packages/celery/__main__.py", line 15, in main
    sys.exit(_main())
  File "/usr/local/lib/python3.6/dist-packages/celery/bin/celery.py", line 213, in main
    return celery(auto_envvar_prefix="CELERY")
  File "/usr/local/lib/python3.6/dist-packages/click/core.py", line 829, in __call__
    return self.main(*args, **kwargs)
  File "/usr/local/lib/python3.6/dist-packages/click/core.py", line 760, in main
    _verify_python3_env()
  File "/usr/local/lib/python3.6/dist-packages/click/_unicodefun.py", line 130, in _verify_python3_env
    " mitigation steps.{}".format(extra)
RuntimeError: Click will abort further execution because Python 3 was configured to use ASCII as encoding for the environment. Consult https://click.palletsprojects.com/python3/ for mitigation steps.

This system supports the C.UTF-8 locale which is recommended. You might be able to resolve your issue by exporting the following environment variables:
```

```shell
export LC_ALL=C.UTF-8
export LANG=C.UTF-8
```

don't forget source COOKIE as well, as update_task requires it.  
```shell
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# . .env
```
kick off celery worker
```shell
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# celery -A bgm worker -l INFO
```
logs look like this
```shell
2024-10-29 02:37:17 [INFO    ] (engine.<lambda>:385) Spider closed (finished)
2024-10-29 02:37:17 [INFO    ] (engine.<lambda>:385) Spider closed (finished)
2024-10-29 02:37:17 [INFO    ] (trace.info:122) Task cron.tasks.update_task[5e5d74bd-b1dd-4100-9219-be02ae3853b2] succeeded in 1.1011360769916791s: 47888
2024-10-29 02:37:17 [INFO    ] (trace.info:122) Task cron.tasks.update_task[a2f4d81c-b6a8-4c12-b165-d56a9331262a] succeeded in 1.1044620119791944s: 192033
```

celery console look like this
```shell
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# celery -A bgm worker -l INFO
/usr/local/lib/python3.6/dist-packages/celery/platforms.py:797: RuntimeWarning: You're running the worker with superuser privileges: this is
absolutely not recommended!

Please specify a different user using the --uid option.

User information: uid=0 euid=0 gid=0 egid=0

  uid=uid, euid=euid, gid=gid, egid=egid,
 
 -------------- celery@dc206ab2eb44 v5.0.5 (singularity)
--- ***** ----- 
-- ******* ---- Linux-6.6.22-linuxkit-x86_64-with-Ubuntu-18.04-bionic 2024-10-29 02:37:13
- *** --- * --- 
- ** ---------- [config]
- ** ---------- .> app:         bgm:0x7fbd10c1c240
- ** ---------- .> transport:   redis://bgm-redis:6379/2
- ** ---------- .> results:     disabled://
- *** --- * --- .> concurrency: 16 (prefork)
-- ******* ---- .> task events: OFF (enable -E to monitor tasks in this worker)
--- ***** ----- 
 -------------- [queues]
                .> celery           exchange=celery(direct) key=celery
                

[tasks]
  . bgm.celery.debug_task
  . cron.tasks.monitor_task
  . cron.tasks.update_task

[2024-10-29 02:37:15,125: INFO/MainProcess] Connected to redis://bgm-redis:6379/2
[2024-10-29 02:37:15,143: INFO/MainProcess] mingle: searching for neighbors
[2024-10-29 02:37:16,170: INFO/MainProcess] mingle: all alone
[2024-10-29 02:37:16,191: INFO/MainProcess] celery@dc206ab2eb44 ready.
[2024-10-29 02:37:16,197: INFO/MainProcess] Received task: cron.tasks.update_task[a2f4d81c-b6a8-4c12-b165-d56a9331262a]  
[2024-10-29 02:37:16,200: INFO/MainProcess] Received task: cron.tasks.update_task[5e5d74bd-b1dd-4100-9219-be02ae3853b2] 
```


4. monitor task
acquire an auth token first, see "How to Auth".

```shell
root@dc206ab2eb44:/usr/local/bangumi-multi-tag# export NSFW_TOKEN=97b30a34f331c92785a3661e66245b5198de0ccc
```

it seems you could export env var for celery or in django shell when experiment.  
```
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


#### celery flower dashboard
include 5555 port in docker compose, then access localhost:5555 for flower dashboard. 

