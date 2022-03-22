目录页爬虫
=======
- [X] save index object to json file  
- [ ] crawled important data from subject page
- [ ] how to store unicode in db, is importing from csv containing chinese character gonna be a problem?  


### Usage
```shell
export COOKIE=YOUR_COOKIE
export POSTGRES_HOST=YOUR_HOST
export POSTGRES_PORT=YOUR_PORT
export POSTGRES_USER=YOUR_USER
export POSTGRES_PASSWORD=YOUR_PASSWORD
export POSTGRES_DATABASE=YOUR_DATABASE
```
Cookie is required to crawl NSFW items.  
```shell
echo 'export COOKIE=YOUR_COOKIE' > .env
. .env
```

```shell
scrapy crawl [index|subject]
```
