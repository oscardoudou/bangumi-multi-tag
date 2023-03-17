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

# react requires node npm
RUN apt-get install -y curl
RUN curl -sL https://deb.nodesource.com/setup_17.x | bash -
RUN apt-get install -y nodejs

RUN apt-get install -y openssh-client git
RUN mkdir -p -m 0600 ~/.ssh && ssh-keyscan github.com >> ~/.ssh/known_hosts
# git clone without exposing credential
RUN --mount=type=ssh git clone git@github.com:oscardoudou/bangumi-multi-tag.git 

# library for psycopg2
RUN apt-get install -y python3-dev libpq-dev

WORKDIR $MYPATH/bangumi-multi-tag
# 根据 requirements.txt 里的记录安装 pip package，确保所有版本之间的兼容性
RUN pip install -r requirements.txt
# build production react folder
WORKDIR frontend/
RUN npm install
RUN npm run build

RUN mkdir -p /var/log/django/bangumi-multi-tag/ 
RUN mkdir -p /home/yz/django/bangumi-multi-tag/

WORKDIR $MYPATH/bangumi-multi-tag
RUN echo "change dir to $PWD"
RUN ./manage.py collectstatic

# use postgres on host
#RUN sed -i 's/0.0.0.0/172.17.0.1/' bgm/settings.py 
RUN sed -i 's/0.0.0.0/host.docker.internal/' bgm/settings.py 
EXPOSE 8000

# create log path
CMD [ "gunicorn", "--bind", "172.17.0.2:8000",  "bgm.wsgi:application"]

