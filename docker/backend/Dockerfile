FROM ychz/backend-base:latest

WORKDIR $MYPATH/bangumi-multi-tag
# use ADD instead of COPY to have a better chance not CACHE the step when docker build
ADD docker/backend/exact_requirements.txt .
# 根据 pip freeze > exact_requirements.txt 里的记录安装 pip package，确保所有版本之间的严格兼容性
# we didn't use full list, we only add necessary component that would otherwise break something if not specify the version.
# eg. pyopenssl will break scrapy if not specify an old version
RUN pip install -r exact_requirements.txt

RUN mkdir -p /var/log/django/bangumi-multi-tag/ 
RUN mkdir -p /home/yz/django/bangumi-multi-tag/

# build backend from local instead of pulling from github, also move down this step to cache more
# notice this overwrite the WORKDIR that exact_requirements.txt at root level will be overwritten by this COPY .
COPY . $MYPATH/bangumi-multi-tag/

EXPOSE 8000

# notice I compromise the binding to get compose working
CMD [ "gunicorn", "--bind", "0.0.0.0:8000",  "bgm.wsgi:application"]


