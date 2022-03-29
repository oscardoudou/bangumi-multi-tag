import React from "react";

function Header(props){
    let cat = props.data
    return (
        <div id="headerNeue2">
        <div className="headerNeueInner clearit">
          <div className="bg musume_4" />
          <a href="/" className="logo">Bangumi 番组计划</a>
          <input type="checkbox" id="navMenuNeueToggle" />    	
          <label htmlFor="navMenuNeueToggle" className="menuCompact" />    
          <div id="navNeue2">
            <div id="menuNeue">
              <ul id="navMenuNeue" className="clearit">
                <li>
                  {
                      cat === 'anime' ?
                      <a href="/anime" className="focus chl anime"><span>动画</span></a> :
                      <a href="/anime" className="top chl anime"><span>动画</span></a>
                  }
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
                <li>
                  {
                    cat === 'book' ?
                    <a href="/book" className="focus chl"><span>书籍</span></a> :
                    <a href="/book" className="top chl"><span>书籍</span></a>
                  }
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
                <li>
                  {
                  cat === 'music' ?
                  <a href="/music" className="focus chl"><span>音乐</span></a> :
                  <a href="/music" className="top chl"><span>音乐</span></a>
                  }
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
                <li>
                  {
                    cat === 'game' ? 
                    <a href="/game" className="focus chl"><span>游戏</span></a> : 
                    <a href="/game" className="top chl"><span>游戏</span></a>
                  }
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
                <li>
                  {
                    cat === 'real' ?
                    <a href="/real" className="focus chl real"><span>三次元</span></a> : 
                    <a href="/real" className="top chl real"><span>三次元</span></a>
                  }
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
    );
}

export default Header