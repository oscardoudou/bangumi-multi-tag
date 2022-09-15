#!/bin/bash
. .env
echo $COOKIE
echo $NSFW_TOKEN
# some env var are need for cron related tests
./manage.py test
