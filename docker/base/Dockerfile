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



