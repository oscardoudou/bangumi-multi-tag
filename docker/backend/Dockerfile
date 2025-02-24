FROM ubuntu:18.04

ENV MYPATH /usr/local

WORKDIR $MYPATH

RUN apt-get update
RUN apt-get install -y python3-pip python-setuptools
RUN ln -s /usr/bin/pip3 /usr/bin/pip

# 安装pip所需依赖
RUN pip install --upgrade setuptools
RUN pip install --ignore-installed wrapt
## 安装pip最新版
#RUN pip install -U pip

# set default python command to python 3
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.6 2

RUN apt-get install -y openssh-client git
RUN mkdir -p -m 0600 ~/.ssh && ssh-keyscan github.com >> ~/.ssh/known_hosts
# git clone without exposing credential, pull docker branch for now
#RUN --mount=type=ssh git clone -b docker git@github.com:oscardoudou/bangumi-multi-tag.git

# library for psycopg2
RUN apt-get install -y python3-dev libpq-dev

WORKDIR $MYPATH/bangumi-multi-tag
COPY docker/backend/exact_requirements.txt .
# 根据 pip freeze > exact_requirements.txt 里的记录安装 pip package，确保所有版本之间的严格兼容性
# we didn't use full list, we only add necessary component that would otherwise break something if not specify the version.
# eg. pyopenssl will break scrapy if not specify an old version
RUN pip install -r exact_requirements.txt

RUN mkdir -p /var/log/django/bangumi-multi-tag/ 
RUN mkdir -p /home/yz/django/bangumi-multi-tag/

# build backend from local instead of pulling from github, also move down this step to cache more
COPY . $MYPATH/bangumi-multi-tag/
# use postgres on host
#RUN sed -i 's/0.0.0.0/172.17.0.1/' bgm/settings.py 
RUN sed -i 's/0.0.0.0/host.docker.internal/' bgm/settings.py

# we won't build react app here, but we do need a template required by django
RUN mkdir -p frontend/build/
COPY docker/backend/index.html frontend/build/index.html

EXPOSE 8000

# notice I compromise the binding to get compose working
CMD [ "gunicorn", "--bind", "0.0.0.0:8000",  "bgm.wsgi:application"]


