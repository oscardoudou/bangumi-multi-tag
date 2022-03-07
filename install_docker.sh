#!/bin/bash
# Prerequisite for calling ScreenshotPipeline
# todo figure out how pass cookie when make a request to local Splash
# install docker copied from https://www.digitalocean.com/community/tutorials/how-to-install-and-use-docker-on-ubuntu-18-04
sudo apt update
sudo apt -y install apt-transport-https ca-certificates curl software-properties-common
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo apt-key add -
sudo add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu bionic stable"
sudo apt update
apt-cache policy docker-ce
sudo apt -y install docker-ce
sudo systemctl status docker

# start splash server
sudo docker run -it -p 8050:8050 --rm scrapinghub/splash







