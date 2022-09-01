#!/usr/bin/env bash

echo 'Start!'

sudo update-alternatives --install /usr/bin/python python /usr/bin/python3.6 2

cd /vagrant

sudo apt-get update
sudo apt-get install tree

## 安装配置mysql8
#if ! [ -e /vagrant/mysql-apt-config_0.8.15-1_all.deb ]; then
#	wget -c https://dev.mysql.com/get/mysql-apt-config_0.8.15-1_all.deb
#fi

#sudo dpkg -i mysql-apt-config_0.8.15-1_all.deb
#sudo DEBIAN_FRONTEND=noninteractivate apt-get install -y mysql-server
#sudo apt-get install -y libmysqlclient-dev

# postgres 
sudo sh -c 'echo "deb http://apt.postgresql.org/pub/repos/apt $(lsb_release -cs)-pgdg main" > /etc/apt/sources.list.d/pgdg.list'
wget --quiet -O - https://www.postgresql.org/media/keys/ACCC4CF8.asc | sudo apt-key add -
sudo apt-get update
sudo apt-get -y install libpq-dev postgresql postgresql-contrib

# react requires node npm
curl -sL https://deb.nodesource.com/setup_17.x | sudo -E bash -
sudo apt-get install -y nodejs

# nginx web server
sudo apt-get install -y nginx

# redis
curl -fsSL https://packages.redis.io/gpg | sudo gpg --dearmor -o /usr/share/keyrings/redis-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/redis-archive-keyring.gpg] https://packages.redis.io/deb $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/redis.list
sudo apt-get update
sudo apt-get install -y redis


# jdk 11
sudo apt install -y default-jre
sudo apt install -y default-jdk

# elasticsearch
curl -fsSL https://artifacts.elastic.co/GPG-KEY-elasticsearch | sudo apt-key add -
echo "deb https://artifacts.elastic.co/packages/7.x/apt stable main" | sudo tee -a /etc/apt/sources.list.d/elastic-7.x.list
sudo apt update
sudo apt install -y elasticsearch

if [ ! -f "/usr/bin/pip" ]; then
  sudo apt-get install -y python3-pip
  sudo apt-get install -y python-setuptools
  sudo ln -s /usr/bin/pip3 /usr/bin/pip
else
  echo "pip3 已安装"
fi

# jq
sudo apt-get install -y jq

# 升级pip，目前存在问题，read timed out，看脸，有时候可以，但大多时候不行
# python -m pip install --upgrade pip
# 换源完美解决
# 安装pip所需依赖
pip install --upgrade setuptools 
pip install --ignore-installed wrapt 
# 安装pip最新版
pip install -U pip 
# 根据 requirements.txt 里的记录安装 pip package，确保所有版本之间的兼容性
pip install -r requirements.txt 

# build production react folder
cd frontend/
npm install
npm run build

# make sure even whoami return vagrant, you could still run psql
sudo su postgres -c "echo 'user1           vagrant                 postgres' >> /etc/postgresql/14/main/pg_ident.conf"

## 设置postgres的vagrant账户的密码为yourpassword
## 创建名为bgm的数据库
## user vagrant is across different databse, but unlike postgres not much privilege
sudo su postgres -c "psql << EOF 
    CREATE USER vagrant PASSWORD 'yourpassword';
    CREATE DATABASE bgm;
EOF"


# 如果想直接进入/vagrant路径下
# 请输入vagrant ssh命令进入
# 手动输入
# 输入ls -a
# 输入 vi .bashrc
# 在最下面，添加cd /vagrant

echo 'All Done!'
