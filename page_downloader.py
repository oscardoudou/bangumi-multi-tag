from bs4 import BeautifulSoup
import urllib3
import sys

def downloadPage(url=''):
    req = urllib3.PoolManager() 
    res = req.request('GET', url)
    soup = BeautifulSoup(res.data, 'html.parser')
    # find <=> select_one <=> select()[0]
    # div = soup.find("div", {"class": "subject_tag_section"}) 
    # divs = soup.select("div.subject_tag_section")
    # print(divs[0].prettify())
    div = soup.select_one("div.subject_tag_section")
    # select also support find/find_all liked ugly syntax
    # for a in divs[0].select('a', {"class": "l"}):
    if div is None:
        print("element not found, stop the process")
        return
    for a in div.select("a.l"):
        print(a)

downloadPage(sys.argv[1])
#downloadPage('https://bangumi.tv/subject/1')
#downloadPage('https://chii.in/subject/1')
