import json
import scrapy
import os
import re
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()

from oauth.services import OAuthTokenService
from bangumi_scraper.items import Index, IndexSubject, SubjectTagRecord, \
    UserSubjectCollection, UserIdName
from bangumi_scraper.settings import HEADERS as Settings_HEADERS
from bangumi_scraper.spiders.dbclient import PostgresClient
from bangumi_scraper.utils import extractDate

def getCookie():
    cookie = os.getenv('COOKIE')
    dict = {}
    cookie = cookie.replace(' ', '').split(';')
    for x in cookie:
        x = x.split('=')
        dict[x[0]] = x[1]
    return dict


subjectTypeLUT = {
    'Book': 1,
    'Anime': 2,
    'Music': 3,
    'Game': 4,
    'Real': 6,
}

# curl 'https://bgm.tv/user/trim21' \
#   -H 'authority: bgm.tv' \
#   -H 'accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9' \
#   -H 'accept-language: en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7' \
#   -H 'cookie: chii_sec_id=FE5TOaqB5HdlMm3Pu07d8Ltaq7BaCatvlbFD; chii_cookietime=2592000; chii_theme_choose=1; __utmz=1.1663621421.718.7.utmcsr=google|utmccn=(organic)|utmcmd=organic|utmctr=(not%20provided); chii_theme=dark; __utmc=1; chii_searchDateLine=0; PHPSESSID=pdk0plabisg1ufti39nqeq8r32; __utma=1.303034480.1654382880.1664167753.1664200723.776; chii_auth=9sGvBThfpdtShpFpYUQLd6DkIkAU9fGU478HYEziH3Zv51dE1KbEalpvZso%2BG7GnfrUsh8NL8C2k7VbrD2PeGRrxiVOofsYQKptn; chii_sid=0qqd2Y; __utmt=1; __utmb=1.232.10.1664200723' \
#   -H 'referer: https://bgm.tv/user/sai' \
#   -H 'sec-ch-ua: "Google Chrome";v="105", "Not)A;Brand";v="8", "Chromium";v="105"' \
#   -H 'sec-ch-ua-mobile: ?0' \
#   -H 'sec-ch-ua-platform: "macOS"' \
#   -H 'sec-fetch-dest: document' \
#   -H 'sec-fetch-mode: navigate' \
#   -H 'sec-fetch-site: same-origin' \
#   -H 'sec-fetch-user: ?1' \
#   -H 'upgrade-insecure-requests: 1' \
#   -H 'user-agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/105.0.0.0 Safari/537.36' \
#   --compressed

# users/ychz/collections?subject_type=4&type=3&limit=30&offset=0'
class UserCollectionSpider(scrapy.Spider):
    name = 'collection'
    handle_httpstatus_list = [404]
    url_template = 'https://api.bgm.tv/v0/users/{}/collections?subject_type=2&type=3&limit=30&offset=0'

    def start_requests(self):
        HEADERS = {
            'accept': 'application/json',
            "User-Agent": Settings_HEADERS['User-Agent']
        }
        # urls_user_ids = []
        url_template = 'https://api.bgm.tv/v0/users/{}/collections?subject_type=2&type=3&limit=30&offset=0'
        url_template_offset = 'https://api.bgm.tv/v0/users/{}/collections?subject_type=2&type=3&limit=30&offset={}'

        for user_id in ['274591']:
        # for user_id in ['706266']:
        # for user_id in ['726152']:
            token = OAuthTokenService.get_valid_token(user_id)
            print(token)
            HEADERS['Authorization'] = f'Bearer {token.access_token}'
            url = url_template.format(user_id)
            # urls_user_ids.append((url, user_id))
        # for url, user_id in urls_user_ids:
            yield scrapy.Request(url=url, headers=HEADERS, callback=self.parse,
                                 meta={'user_id': user_id, 'status': 3})

    def parse(self, response, **kwargs):
        # from scrapy.shell import inspect_response
        print('user_id: {}'.format(response.meta['user_id']))
        print("headers: {}".format(response.request.headers))
        headers = response.request.headers
        # inspect_response(response, self)
        user_id = response.meta['user_id']
        status = response.meta['status']
        is_redirect = False
        if 'is_redirect' in response.meta:
            is_redirect = response.meta['is_redirect']
        if response.status != 200:
            # this request mean to let scrapy follow redirection of the user_id url to get special user_name
            # we include a redirect flag field in meta, so when it enter parse, we could distinguish it from
            # normal requests
            yield scrapy.Request(url='https://bgm.tv/user/{}'.format(user_id), headers=headers, callback=self.parse,
                                 meta={'user_id': user_id, 'status': 3, 'is_redirect': True})
            return
        if is_redirect:
            user_name = response.url.rsplit('/', 1)[-1]
            yield UserIdName(user_id=user_id, user_name=user_name)
            yield scrapy.Request(url=self.url_template.format(user_name), headers=headers, callback=self.parse,
                                 meta={'user_id': user_id, 'status': 3, 'user_name': user_name})
            return
        api_json = json.loads(response.text)
        offset = api_json['offset']
        total = api_json['total']
        if offset + 30 < total:
            base_url = response.url.rsplit('offset=')[0]
            new_offset = min(offset + 30, total)
            new_offset_url = base_url + 'offset={}'.format(new_offset)
            yield scrapy.Request(url=new_offset_url, headers=headers, callback=self.parse,
                                 meta={'user_id': user_id, 'status': 3})

        for collection in api_json['data']:
            collection_subject_id = collection['subject_id']
            collection_updated_at = collection['updated_at']
            collection_comment = collection['comment']
            collection_tags = ' '.join(collection['tags'])
            # this data type we write only once, timeline data would have
            # every entry while collection would only have the latest record
            # of given subject_id and user_id
            yield UserSubjectCollection(subject_id=collection_subject_id,
                                        user_id=user_id,
                                        status=status,
                                        updated_at=collection_updated_at,
                                        comment=collection_comment,
                                        tags=collection_tags)



class SubjectSpider(scrapy.Spider):
    name = 'subject'
    cookie = getCookie()
    # cursor = PostgresClient().execute('select id from subjects where nsfw order by id')
    # # sql result to list, a little complicated
    # nsfw_ids = [i[0] for i in cursor.fetchall()]

    def start_requests(self):
        urls = []
        for i in self.nsfw_ids:
            urls.append('https://bangumi.tv/subject/{}'.format(i))
        for url in urls:
            yield scrapy.Request(url=url, cookies=self.cookie, headers=HEADERS,
                                 callback=self.parse)

    def parse(self, response, **kwargs):
        # from scrapy.shell import inspect_response
        # inspect_response(response, self)
        subject_id = int(response.url.rsplit('/', 1)[-1])
        subject_type, subject_type_id = self.parseSubjectTypeId(response)
        date = self.parseDate(subject_type, response)
        tag = self.parseTag(response)
        rating, votes, ranking = self.parseRating(response)
        name, name_cn = self.parseName(response)
        img_url = self.parseImageUrl(response)

        yield SubjectTagRecord(subject_id=subject_id,
                               subject_type_id=subject_type_id,
                               name=name,
                               name_cn=name_cn,
                               img_url=img_url,
                               date=extractDate(date),
                               tag=tag,
                               rating=rating,
                               votes=votes,
                               ranking=ranking)
        # print(name)
        # print(name_cn)
        # print(img_url)
        # print(subject_type_id)
        # print(date)
        # print(extractDate(date))
        # print(tag)
        # print(rating, votes, ranking)

    def parseImageUrl(self, response):
        img_url = response.xpath('//div[@id="bangumiInfo"]/div/div/a/img/@src').extract()[0]
        return img_url

    def parseName(self, response):
        name = response.xpath('//h1[@class="nameSingle"]/a/text()').extract()[0]
        infobox_name = response.xpath(u'//span[./text()="中文名: "]/following::text()[1]').extract()
        name_cn = infobox_name[0] if len(infobox_name) == 1 else None

        return name, name_cn

    def parseRating(self, response):
        dist = response.xpath('//*[@id="ChartWarpper"]/ul/li/a/span[2]/text()').extract()
        rank = response.xpath('//small[@class="alarm"]/text()').extract()
        votes = response.xpath('//div[@id="ChartWarpper"]/div/small/span/text()').extract()
        rating = {}
        for rate_lvl in range(10, 0, -1):
            rating[rate_lvl] = int(dist[10-rate_lvl][1:-1])
        return rating, int(votes[0]), int(rank[0][1:]) if len(rank) == 1 else None



    def parseTag(self, response):
        tag_marked_cnt = response.xpath('//div[@class="subject_tag_section"]/div/a/small/text()').extract()
        tag_names = response.xpath('//div[@class="subject_tag_section"]/div/a/span/text()').extract()

        tag_more_names = response.xpath('//div[@class="subject_tag_section"]/div/span/a/span/text()').extract()
        tag_more_marked_cnt = response.xpath('//div[@class="subject_tag_section"]/div/span/a/small/text()').extract()
        tag = {}
        tag_total_cnt = len(tag_names)
        for i in range(tag_total_cnt):
            tag[tag_names[i]] = int(tag_marked_cnt[i])

        tag_more_total_cnt = len(tag_more_names)
        for i in range(tag_more_total_cnt):
            tag[tag_more_names[i]] = int(tag_more_marked_cnt[i])
        return tag

    def parseSubjectTypeId(self, response):
        type_rank_div = response.css('.global_rating div div small:nth-child(1)::text').extract()[0]
        subject_type = re.search('^.*Bangumi (.*) Ranked.*$', type_rank_div,
                                 re.IGNORECASE).group(1)
        subject_type_id = subjectTypeLUT[subject_type]
        return subject_type, subject_type_id

    def parseDate(self, subject_type, response):
        if subject_type == 'Book':
            date = response.xpath(
                u'//span[./text()="发售日: "]/following::text()[1]').extract()

        elif subject_type == 'Anime':
            date = response.xpath(
                u'//span[./text()="放送开始: "]/following::text()[1]').extract()
            # Movie
            if len(date) == 0:
                date = response.xpath(
                    u'//span[./text()="上映年度: "]/following::text()[1]').extract()
            # OVA/OAD
            if len(date) == 0:
                date = response.xpath(
                    u'//span[./text()="发售日: "]/following::text()[1]').extract()

        elif subject_type == 'Music':
            date = response.xpath(
                u'//span[./text()="发售日期: "]/following::text()[1]').extract()

        elif subject_type == 'Game':
            date = response.xpath(u'//span[./text()="发售日: "]/following::text()[1]').extract()
            if len(date) == 0:
                date = response.xpath(u'//span[./text()="发行日期: "]/following::text()[1]').extract()

        elif subject_type == 'Real':
            date = response.xpath(
                u'//span[./text()="开始: "]/following::text()[1]').extract()

        if len(date) >= 1:
            return date[0]
        else:
            return ''


class IndexSpider(scrapy.Spider):
    name = 'index'
    cookie = getCookie()

    def start_requests(self):
        urls = []
        for i in range(24629, 24630):
            urls.append('https://bangumi.tv/index/{}'.format(i))
        for url in urls:
            yield scrapy.Request(url=url, cookies=self.cookie,
                                 headers=HEADERS, callback=self.parse)

    def parse(self, response):
        from scrapy.shell import inspect_response
        inspect_response(response, self)
        index_id = response.url.rsplit('/', 1)[-1]
        title = response.css('#header h1::text').get()
        author_name = response.xpath('//*[@id="columnSubjectBrowserA"]/div[1]/a').css('a::text').get()
        index_meta = response.xpath('//*[@id="columnSubjectBrowserA"]/div[1]/span/span')
        created_at = index_meta.css('span::text').extract()[0]

        if len(index_meta) == 2:
            fav_cnt = int(index_meta.css('span::text').extract()[1])
        else:
            fav_cnt = 0

        lines = []
        for line in response.css(
                '.line_detail span ::text, .line_detail span a::attr(href)').extract():
            # remove linebreak \r\n, which is default lineterminator in csv
            lines.append(line.strip())
        description = '<br>'.join(lines)

        yield Index(index_id=index_id, title=title, author_name=author_name,
                    fav_cnt=fav_cnt, created_at=created_at,
                    description=description)

        subject_urls = response.css(
            '#browserItemList .subjectCover::attr(href)').extract()
        subject_names = response.css('#browserItemList h3 a::text').extract()
        # below won't return null if no comment_box
        # response.css('#browserItemList #comment_box .text::text').extract()
        comments = []
        for item in response.css('#browserItemList .item.clearit'):
            # get is same as extract_first()
            comment = item.css('#comment_box .text::text').get()
            # remove line break within comment
            comments.append(comment.replace('\n', '').replace('\r', '').strip() if comment else comment)

        for i in range(len(subject_urls)):
            subject_id = subject_urls[i].rsplit('/', 1)[-1]
            subject_name = subject_names[i]
            comment = comments[i]
            yield IndexSubject(index_id=index_id, subject_id=subject_id,
                               subject_name=subject_name, comment=comment)

    def close(self, reason):
        start_time = self.crawler.stats.get_value('start_time')
        finish_time = self.crawler.stats.get_value('finish_time')
        print('Total run time: {}'.format(finish_time - start_time))