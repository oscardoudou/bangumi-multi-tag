目录页爬虫
=======
- [X] save index object to json file  
- [ ] how to store unicode in db, is importing from csv containing chinese character gonna be a problem?  


### Usage
Cookie is required to crawl NSFW items.  
```shell
echo 'export COOKIE=YOUR_COOKIE' > .env
. .env
```

```shell
scrapy crawl index
```
