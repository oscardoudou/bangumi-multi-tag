from bs4 import BeautifulSoup
import urllib3

def downloadPage(url=''):
    req = urllib3.PoolManager() 
    res = req.request('GET', url)
    soup = BeautifulSoup(res.data, 'html.parser')
#    tag_section='<div class="subject_tag_section">'
    #div = soup.get_one("div", {"class": "subject_tag_section"}) 
    for a in soup.findAll('a'):
        print(a)

downloadPage('https://bangumi.tv/subjects/1')
#downloadPage('https://bangumi.tv/index/24629')
