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
or normal exit would cause docekr exit immediately. Ctrl + q  ctrl + p  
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
cd backend/
DOCKER_BUILDKIT=1 docker build -t backend --ssh default .
cd ../frontend/
DOCKER_BUILDKIT=1 docker build -t frontend --ssh default .
cd ../nginx/
docker build . -t ychz/nginx 
```
run  
```shell
docker compose up -d
```
Caveat   
notice in backend/Dockerfile last line, I compromise the binding IP, as I can't   
figure out the fixed ip of backend container, it sometimes is 172.29.X.X sometimes   
is 172.30.X.X .   


