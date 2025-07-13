FROM ubuntu:18.04

ENV MYPATH /usr/local

WORKDIR $MYPATH

RUN apt-get update

# react requires node npm
RUN apt-get install -y curl
RUN curl -sL https://deb.nodesource.com/setup_17.x | bash -
RUN apt-get install -y nodejs

RUN apt-get install -y openssh-client git
RUN mkdir -p -m 0600 ~/.ssh && ssh-keyscan github.com >> ~/.ssh/known_hosts
# git clone without exposing credential
RUN --mount=type=ssh git clone git@github.com:oscardoudou/frontend.git 


WORKDIR $MYPATH/frontend
# build production react folder
RUN npm install
RUN npm run build

# Keep the container running
CMD ["sh", "-c", "sleep infinity"]



