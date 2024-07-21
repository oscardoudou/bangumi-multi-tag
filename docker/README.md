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

###troubleshoot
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


