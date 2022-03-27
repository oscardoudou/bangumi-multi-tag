import React from 'react';
import './App.css';

class App extends React.Component{
  constructor(props){
      super(props);
        this.state = {
            results:[],
            total_results: 0,
            total_pages: 0,
            page_number: 1,
            has_next_page: false,
        }
        // this.fetchTask = this.fetchTask.bind(this)
  }

  componentDidMount(){
    this.fetchTask()
  }

  fetchTask(){
    console.log('Fetching...')
    fetch('http://localhost:1000/api/tags/?cat=2&size=100')
    .then(response => response.json())
    .then(data => {
        this.setState({
          results: data['results'],
          total_results: data['total_results'],
          total_pages: data['total_pages'],
          page_number: data['page_number'],
          has_next_page: data['has_next_page'],
        })
    })
  }

  render(){
    var results = this.state.results
    var total_pages = this.state.total_pages
    var page_number = this.state.page_number
    if (results.length == 0) 
      return null
    console.log('should only be called once')
    console.log(results)
    return (
        <div>
        <meta charSet="utf-8" />
        <meta content="width=device-width, initial-scale=1, maximum-scale=1, minimum-scale=1" name="viewport" />
        <title>Bangumi 动画标签</title>
        <meta name="keywords" content="Bangumi 动画标签,ACG,anime,comic,game,music,动漫,音乐,游戏,动画,漫画,番组,bangumi,chii,chobits" />
        <meta name="description" content="Bangumi 动画标签" />
        <link rel="search" type="application/opensearchdescription+xml" href="https://bangumi.tv/static/xml/opensearch_bgm.xml" title="Bangumi 番组计划" />
        <link rel="shortcut icon" href="/img/favicon.ico" type="image/x-icon" />
        <link rel="apple-touch-icon-precomposed" href="/img/ico/ico_ios.png" />
        <div id="wrapperNeue" className="wrapperNeue">
          <div id="headerNeue2">
            <div className="headerNeueInner clearit">
              <div className="bg musume_4" />
              <a href="/" className="logo">Bangumi 番组计划</a>
              <input type="checkbox" id="navMenuNeueToggle" />    	
              <label htmlFor="navMenuNeueToggle" className="menuCompact" />    
              <div id="navNeue2">
                <div id="menuNeue">
                  <ul id="navMenuNeue" className="clearit">
                    <li><a href="/anime" className="focus chl anime"><span>动画</span></a>
                      <div className="clear" />
                      <ul className="clearit">
                        <li><a href="/anime/chart" className="nav">排行榜</a></li>
                        <li><a href="/calendar" className="nav">每日放送</a></li>
                        <li><a href="/anime/tag" className="nav">动画标签</a></li>
                        <li><a href="/anime/browser" className="nav">分类浏览</a></li>
                        <li><a href="/anime/blog" className="nav">动画日志</a></li>
                        <li><div className="sep">我看</div></li>
                        <li><a href="/anime/list/ychz/do" className="nav">在看</a></li>
                        <li><a href="/anime/list/ychz/wish" className="nav">想看</a></li>
                        <li><a href="/anime/list/ychz/collect" className="nav">看过</a></li>
                        <li><a href="/anime/list/ychz/on_hold" className="nav">搁置</a></li>
                        <li><a href="/anime/list/ychz/dropped" className="nav">抛弃</a></li>
                      </ul>
                    </li>
                    <li><a href="/book" className="top chl"><span>书籍</span></a>
                      <div className="clear" />
                      <ul className="clearit">
                        <li><a href="/book/chart" className="nav">排行榜</a></li>
                        <li><a href="/book/tag" className="nav">图书标签</a></li>
                        <li><a href="/book/browser" className="nav">分类浏览</a></li>
                        <li><a href="/book/blog" className="nav">图书日志</a></li>
                        <li><div className="sep">我读</div></li>
                        <li><a href="/book/list/ychz/do" className="nav">在读</a></li>
                        <li><a href="/book/list/ychz/wish" className="nav">想读</a></li>
                        <li><a href="/book/list/ychz/collect" className="nav">读过</a></li>
                        <li><a href="/book/list/ychz/on_hold" className="nav">搁置</a></li>
                        <li><a href="/book/list/ychz/dropped" className="nav">抛弃</a></li>
                      </ul>
                    </li>
                    <li><a href="/music" className="top chl"><span>音乐</span></a>
                      <div className="clear" />
                      <ul className="clearit">
                        <li><a href="/music/chart" className="nav">排行榜</a></li>
                        <li><a href="/music/tag" className="nav">音乐标签</a></li>
                        <li><a href="/music/browser" className="nav">浏览全部</a></li>
                        <li><a href="/music/blog" className="nav">音乐日志</a></li>
                        <li><div className="sep">我听</div></li>
                        <li><a href="/music/list/ychz/do" className="nav">在听</a></li>
                        <li><a href="/music/list/ychz/wish" className="nav">想听</a></li>
                        <li><a href="/music/list/ychz/collect" className="nav">听过</a></li>
                        <li><a href="/music/list/ychz/on_hold" className="nav">搁置</a></li>
                        <li><a href="/music/list/ychz/dropped" className="nav">抛弃</a></li>
                      </ul>
                    </li>
                    <li><a href="/game" className="top chl"><span>游戏</span></a>
                      <div className="clear" />
                      <ul className="clearit">
                        <li><a href="/game/chart" className="nav">排行榜</a></li>
                        <li><a href="/game/tag" className="nav">游戏标签</a></li>
                        <li><a href="/game/browser" className="nav">平台浏览</a></li>
                        <li><a href="/game/blog" className="nav">游戏日志</a></li>
                        <li><div className="sep">我玩</div></li>
                        <li><a href="/game/list/ychz/do" className="nav">在玩</a></li>
                        <li><a href="/game/list/ychz/wish" className="nav">想玩</a></li>
                        <li><a href="/game/list/ychz/collect" className="nav">玩过</a></li>
                        <li><a href="/game/list/ychz/on_hold" className="nav">搁置</a></li>
                        <li><a href="/game/list/ychz/dropped" className="nav">抛弃</a></li>
                      </ul>
                    </li>
                    <li><a href="/real" className="top chl real"><span>三次元</span></a>
                      <div className="clear" />
                      <ul className="clearit">
                        <li><a href="/real/chart" className="nav">排行榜</a></li>
                        <li><a href="/real/tag" className="nav">三次元标签</a></li>
                        <li><a href="/real/blog" className="nav">三次元日志</a></li>
                        <li><a href="/real/browser/platform/jp" className="nav">日剧</a></li>
                        <li><a href="/real/browser/platform/en" className="nav">欧美剧</a></li>
                        <li><div className="sep">我看</div></li>
                        <li><a href="/real/list/ychz/do" className="nav">在看</a></li>
                        <li><a href="/real/list/ychz/wish" className="nav">想看</a></li>
                        <li><a href="/real/list/ychz/collect" className="nav">看过</a></li>
                        <li><a href="/real/list/ychz/on_hold" className="nav">搁置</a></li>
                        <li><a href="/real/list/ychz/dropped" className="nav">抛弃</a></li>
                      </ul>
                    </li>
                    <li><a href="/mono" className="top"><span>人物</span></a>
                      <div className="clear" />
                      <ul className="clearit">
                        <li><a href="/character" className="nav">虚构人物</a></li>
                        <li><a href="/person" className="nav">现实人物</a></li>
                        <li><div className="sep">我</div></li>
                        <li><a href="/mono/update" className="nav">关注人物更新</a></li>
                        <li><a href="/user/ychz/mono/character" className="nav">收藏的角色</a></li>
                        <li><a href="/user/ychz/mono/person" className="nav">收藏的人物</a></li>				
                      </ul>
                    </li>
                    <li><a href="/rakuen" className="top_lite"><span>超展开</span></a></li>
                    <li><a href="/group" className="top"><span>小组</span></a>
                      <div className="clear" />
                      <ul className="clearit">
                        <li><a href="/group/discover" className="nav">随便看看</a></li>
                        <li><a href="/group/all" className="nav">所有小组</a></li>
                        <li><div className="sep">我</div></li>
                        <li><a href="/group/my_topic" className="nav">发表的话题</a></li>
                        <li><a href="/group/my_reply" className="nav">回复的话题</a></li>
                        <li><a href="/group/mine" className="nav">参加的小组</a></li>
                      </ul>
                    </li>
                    <li><a href="#" className="top"><span>探索</span></a>
                      <div className="clear" />
                      <ul className="explore clearit">
                        <li className="single"><a href="/timeline">时空管理局</a></li>		
                        <li className="group">
                          <span><a href="/blog">日志</a><a href="/index">目录</a><a href="/wiki">维基人</a></span>
                        </li>				
                        <li className="group"><span><a href="/magi">MAGI 问答</a><a href="/dollars">Dollars</a></span></li>				
                        <li className="group">
                          <span className="root">客户端</span>
                          <span><a href="/onair">onAir</a><a href="/group/topic/5155">Mobile</a></span>
                        </li>				
                      </ul>
                    </li>
                    <li className="doujin"><a href="http://doujin.bangumi.tv">天窗联盟</a></li>
                  </ul>	
                </div>
              </div>
              <div className="idBadgerNeue">
                <a className="avatar" href="https://bangumi.tv/user/ychz"><span className="avatarNeue avatarSize32 ll" style={{backgroundImage: 'url("//lain.bgm.tv/pic/user/l/000/27/45/274591.jpg?r=1613367633")'}} /></a>
                <ul id="badgeUserPanel">
                  <li><a href="https://bangumi.tv/user/ychz">时光机</a></li>
                  <li><a href="https://bangumi.tv/user/ychz/blog">日志</a></li>
                  <li><a href="https://bangumi.tv/user/ychz/mono">人物</a></li>
                  <li><a href="https://bangumi.tv/user/ychz/index">目录</a></li>
                  <li><a href="https://bangumi.tv/user/ychz/timeline">时间胶囊</a></li>
                  <li><a href="https://bangumi.tv/user/ychz/groups">小组</a></li>
                  <li><a href="https://bangumi.tv/user/ychz/friends">好友</a></li>
                  <li><a href="https://bangumi.tv/user/ychz/wiki">维基</a></li>
                  <li className="row"><a href="http://doujin.bangumi.tv/user/ychz">天窗专页</a></li>
                  <li className="row"><a href="https://bangumi.tv/pm">短信</a> | <a href="https://bangumi.tv/settings">设置</a> | <a href="https://bangumi.tv/logout/07215a94">登出</a></li>
                </ul>
              </div><div id="headerSearchWrapper">
                <div id="headerSearch">
                  <form action="/subject_search" method="post">
                    <div className="inner">
                      <select name="cat" id="siteSearchSelect">
                        <option value="all">全部</option>
                        <option value={2} defaultValue="selected">动画</option>
                        <option value={1}>书籍</option>
                        <option value={4}>游戏</option>
                        <option value={3}>音乐</option>
                        <option value={6}>三次元</option>
                        <option value="person">人物</option>			
                      </select>
                      <input id="search_text" name="search_text" className="textfield" type="text" />
                      <input type="submit" name="submit" defaultValue="搜索" className="search" />
                    </div>
                  </form>
                </div>   
              </div>  
            </div>
          </div>
          <div id="main" className="png_bg"><div id="header">
              <h1>Bangumi 动画标签</h1>
            </div>
            <div className="columns clearit">
              <div id="columnA" className="column">
                <div id="tagList">

                
                {
                  results.map(function(tag, index){
                    return(
                      <>
                        <a href={'/anime/tag/'+tag.name} className="l level1">{tag.name}</a><small className="grey">({tag.count})</small> &nbsp;
                      </>
                    )
                  })
                }

                </div>
                <hr className="board" />
                <div id="multipage"><div className="page_inner"><strong className="p_cur">1</strong><a href="?page=2" className="p">2</a><a href="?page=3" className="p">3</a><a href="?page=4" className="p">4</a><a href="?page=5" className="p">5</a><a href="?page=6" className="p">6</a><a href="?page=7" className="p">7</a><a href="?page=8" className="p">8</a><a href="?page=9" className="p">9</a><a href="?page=10" className="p">10</a><a href="?page=2" className="p">››</a><a href="?page=999" className="p">›|</a><a className="p_pages" style={{padding: '0px'}}><input className="inputtext" style={{width: '30px'}} type="text" name="custompage" onkeydown="if(event.keyCode==13) {window.location='?page='+this.value + ''; return false;}" /></a><span className="p_edge">(&nbsp;{page_number}&nbsp;/&nbsp;{total_pages}&nbsp;)</span></div></div>
              </div>
              <div id="columnB" className="column"><div className="SidePanel png_bg" align="left">
                  <h2>标签搜索</h2>
                  <form id="tagSearch" name="tagSearch" action="/search/tag" method="POST">
                    <div className="inner clearit">
                      <select name="cat" id="siteSearchSelect" className="form">
                        <option value={2} selected="selected">动画</option>
                        <option value={1}>书籍</option>
                        <option value={4}>游戏</option>
                        <option value={3}>音乐</option>
                        <option value={6}>三次元</option>		
                      </select> 
                      <input type="text" name="search_text" size={19} className="inputtext" />
                      <div className="search">
                        <input type="submit" defaultValue="搜索" className="btnPink" />
                      </div>
                    </div>
                  </form>
                </div><div className="SidePanelLow png_bg">
                  <h2>分类浏览</h2>
                  <div className="innerWrapper">
                    <ul className="cata4c clearit">
                      <li><a href="/anime/browser" className="l">全部</a></li>    
                      <li><a href="/anime/browser/tv" className="l ">TV</a></li>
                      <li><a href="/anime/browser/web" className="l ">WEB</a></li>
                      <li><a href="/anime/browser/ova" className="l ">OVA</a></li>
                      <li><a href="/anime/browser/movie" className="l ">剧场版</a></li>
                      <li><a href="/anime/browser/misc" className="l ">其他</a></li>
                    </ul>
                  </div>
                </div>
                <div className="SidePanelLow png_bg">
                  <h2>时间浏览</h2>
                  <div className="innerWrapper">
                    <ul id="airTimeMenu" className="cata4c clearit">
                      <li id="futureAirTime"><a href="#" className="l">来年们</a></li>
                      <li className="airYear"><a href="/anime/browser/airtime/2022" className="l">2022年</a></li>
                      <li className="airYear"><a href="/anime/browser/airtime/2021" className="l">2021年</a></li>
                      <li className="airYear"><a href="/anime/browser/airtime/2020" className="l">2020年</a></li>
                      <li className="airYear"><a href="/anime/browser/airtime/2019" className="l">2019年</a></li>
                      <li className="airYear"><a href="/anime/browser/airtime/2018" className="l">2018年</a></li>
                      <li className="airYear"><a href="/anime/browser/airtime/2017" className="l">2017年</a></li>
                      <li className="airYear"><a href="/anime/browser/airtime/2016" className="l">2016年</a></li>
                      <li className="airYear"><a href="/anime/browser/airtime/2015" className="l">2015年</a></li>
                      <li className="airYear"><a href="/anime/browser/airtime/2014" className="l">2014年</a></li>
                      <li className="airYear"><a href="/anime/browser/airtime/2013" className="l">2013年</a></li>
                      <li id="pastAirTime"><a href="#" className="l">往年们</a></li>
                    </ul>
                  </div>
                </div>
                <div className="menu_inner" align="left">
                  <a href="/tag" className="l">浏览热门标签</a><br />
                  <a href="/anime" className="l">返回动画频道</a>
                </div>
              </div>
            </div><div id="footer">
              <ul id="footerLinks" className="clearit">
                <li className="first">
                  <dl>
                    <dt>关于我们</dt>
                    <dd><a href="https://bangumi.tv/about">关于我们</a></dd>
                    <dd><a href="https://bangumi.tv/about/guideline">社区指导原则</a></dd><dd>
                    </dd><dd><a href="https://bangumi.tv/about/copyright">版权声明</a></dd><dd>
                    </dd><dd><a href="https://bangumi.tv/about/link2us">链接我们</a></dd><dd>
                    </dd></dl>
                </li>
                <li>
                  <dl>
                    <dt>获取帮助</dt>
                    <dd><a href="https://bangumi.tv/help/bbcode">BBCode</a></dd>
                    <dd><a href="https://bangumi.tv/group/forum">站务论坛</a></dd>
                    <dd><a href="https://bangumi.tv/group/dev">番组开发</a></dd>
                    <dd><a href="https://bangumi.tv/group/issues">BUG追踪</a></dd>
                    <dd><a href="https://bangumi.tv/group/doujin">天窗站务</a></dd>
                  </dl>
                </li>
                <li>
                  <dl>
                    <dt>特别推荐</dt>
                    <dd><a href="https://bangumi.tv/award/2021">年鉴 2021</a> | <a href="https://bangumi.tv/award/2020">20</a> | <a href="https://bangumi.tv/award/2019">19</a> | <a href="https://bangumi.tv/award/2018">18</a> | <a href="https://bangumi.tv/award/2017">17</a> |  <a href="https://bangumi.tv/award/2016">16</a> |  <a href="https://bangumi.tv/award/2015">15</a> | <a href="https://bangumi.tv/award/2014">14</a> |  <a href="https://bangumi.tv/award/2013">13</a> | <a href="https://bangumi.tv/award/2012">12</a> | <a href="https://bangumi.tv/award/2011">11</a> | <a href="https://bangumi.tv/award/2010">10</a></dd>
                    <dd><a href="https://bangumi.tv/group/wiki">番組WIKI計画</a></dd>
                    <dd><a href="https://bangumi.tv/onair">onAir 客户端</a></dd>
                    <dd><a href="https://bangumi.tv/tokei">etokei 绘时计</a></dd>
                  </dl>
                </li>
                <li className="last">
                  <dl>
                    <dt>更多</dt>
                    <dd><a href="https://bangumi.tv/dev/app">开发者平台</a></dd>
                    <dd><a href="https://bangumi.tv/index">目录</a></dd>
                    <dd><a href="https://bangumi.tv/wiki">维基人</a></dd>
                    <dd><a href="https://bangumi.tv/magi">MAGI 问答</a></dd>
                    <dd><a href="https://bangumi.tv/goodies">周边</a></dd>
                    <dd><a href="https://bangumi.tv/dollars">Dollars</a></dd>
                  </dl>
                </li>
              </ul><div className="copyright"><small className="grey">© 2008-2022 Bangumi (a.k.a.Chobits), some rights reserved | r351</small></div>
            </div>
          </div></div>
        <div className="homeBg" />
        <div id="dock">
          <div className="content">
            <ul className="clearit">
              <li className="first"><a href="https://bangumi.tv/user/ychz">oscardoudou</a></li>
              <li><a href="https://bangumi.tv/notify/all">提醒</a> | <a href="https://bangumi.tv/pm">短信</a> | <a href="https://bangumi.tv/settings">设置</a> | <a href="https://bangumi.tv/logout/07215a94" target="_self">登出</a></li>
              <li className="last"><a href="#;" id="toggleTheme" /></li>
              <li className="last"><a href="#;" id="showrobot">&nbsp;</a></li>
            </ul>
          </div>
        </div>

      </div>
    );
  }
}

export default App;
