from bs4 import BeautifulSoup
import urllib3

def downloadPage(url=''):
    req = urllib3.PoolManager() 
    res = req.request('GET', url)
    soup = BeautifulSoup(res.data, 'html.parser')
    # find <=> select_one
    # div = soup.find("div", {"class": "subject_tag_section"}) 
    # div = soup.select_one("div.subject_tag_section")
    divs = soup.select("div.subject_tag_section")
    # print(divs[0].prettify())
    # select also support find/find_all liked ugly syntax
    # for a in divs[0].select('a', {"class": "l"}):
    for a in divs[0].select("a.l"):
        print(a)

downloadPage('https://bangumi.tv/subject/1')
#downloadPage('https://chii.in/subject/1')
