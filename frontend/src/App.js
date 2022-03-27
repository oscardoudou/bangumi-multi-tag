import React from 'react';
import './App.css';

class App extends React.Component{
  
  fetchTask(){
    console.log('Fetching...')
    fetch('http://localhost:1000/api/indexes/?order_by=fav_cnt/')
    .then(response => response.json())
    .then(data => console.log(data))
  }

  render(){
    this.fetchTask()
    return (
      <div className="columns clearit">
        <button onClick={this.handleClick}>hello</button>
                <div id="columnSubjectBrowserA" className="column">
                  <div id="browserTools" className="clearit">
                    <a href="/anime/tag/%E9%87%8C%E7%95%AA/?sort=rank"
                       className="l">按排名排序</a> · <a
                      href="/anime/tag/%E9%87%8C%E7%95%AA/?sort=date"
                      className="l">按日期排序</a> · <a
                      href="/anime/tag/%E9%87%8C%E7%95%AA/?sort=title"
                      className="l">按名称排序</a>
  
                    <ul id="browserTypeSelector" className="browserTypeSelector">
                      <li><a href="#"
                             id="list_selector"><span>精简</span></a></li>
                      <li><a href="#" id="full_selector"
                             className="active"><span>列表</span></a></li>
                      <li><a href="#"
                             id="grid_selector"><span>网格</span></a></li>
                    </ul>
                    <div className="section">
                      <ul id="browserItemList" className="browserFull">
                      <li id="item_73206" className="item odd clearit">
                        <a href="/subject/73206"
                           className="subjectCover cover ll">
              <span className="image">
                          <img
                              src="//lain.bgm.tv/pic/cover/c/09/e5/73206_sNcmm.jpg"
                              className="cover"/>
                      </span>
                          <span className="overlay"></span>
  
                        </a>
                        <div className="inner">
                          <h3>
  
  
                            <a href="/subject/73206"
                               className="l">1+2=Paradise</a> <small
                              className="grey">1+2＝パラダイス</small>
                          </h3>
  
  
                          <p className="info tip">
                            2话 / 1990-02-23 / 上村純子 </p>
                          <p className="rateInfo">
                            <span className="starstop-s"><span
                                className="starlight stars6"></span></span> <small
                              className="fade">5.6</small> <span
                              className="tip_j">(39人评分)</span>
                          </p>
  
  
                        </div>
                      </li>
                      <li id="item_350058" className="item even clearit">
                        <a href="/subject/350058"
                           className="subjectCover cover ll">
              <span className="image">
                          <img
                              src="//lain.bgm.tv/pic/cover/c/89/16/350058_mxoh4.jpg"
                              className="cover"/>
                      </span>
                          <span className="overlay"></span>
  
                        </a>
                        <div className="inner">
                          <h3>
  
  
                            <a href="/subject/350058"
                               className="l">强化了1000倍的●●●任何女人都会发出怪异的声音</a> <small
                              className="grey">1000倍強化●●●でどんな女もドロッドロのあっへあへ The
                            Motion Anime</small>
                          </h3>
  
  
                          <p className="info tip">
                            1话 / 2021-09-10 </p>
                          <p className="rateInfo">
                            <span className="tip_j">(少于10人评分)</span>
                          </p>
  
  
                        </div>
                      </li>
                      <li id="item_304032" className="item odd clearit">
                        <a href="/subject/304032"
                           className="subjectCover cover ll">
              <span className="image">
                          <img
                              src="//lain.bgm.tv/pic/cover/c/3d/82/304032_A6Fvm.jpg"
                              className="cover"/>
                      </span>
                          <span className="overlay"></span>
  
                        </a>
                        <div className="inner">
                          <h3>
  
  
                            <a href="/subject/304032" className="l">100圆动画</a>
                            <small className="grey">100円アニメ。</small>
                          </h3>
  
  
                          <p className="info tip">
                            2话 / 2012年10月13日 </p>
                          <p className="rateInfo">
                            <span className="starstop-s"><span
                                className="starlight stars5"></span></span> <small
                              className="fade">5.0</small> <span
                              className="tip_j">(10人评分)</span>
                          </p>
  
  
                        </div>
                      </li>
                      <li id="item_7062" className="item even clearit">
                        <a href="/subject/7062" className="subjectCover cover ll">
              <span className="image">
                          <img
                              src="//lain.bgm.tv/pic/cover/c/6c/f7/7062_fO7hv.jpg"
                              className="cover"/>
                      </span>
                          <span className="overlay"></span>
  
                        </a>
                        <div className="inner">
                          <h3>
                            <a href="/subject/7062" className="l">11eyes OVA</a>
                            <small className="grey">11eyes volume7 OVA
                              Special</small>
                          </h3>
  
                          <span className="rank"><small>Rank </small>6339</span>
                          <p className="info tip">
                            1话 / 2010年6月25日 / 下田正美 / Lass / 原将治 </p>
                          <p className="rateInfo">
                            <span className="starstop-s"><span
                                className="starlight stars6"></span></span> <small
                              className="fade">5.6</small> <span
                              className="tip_j">(446人评分)</span>
                          </p>
  
  
                        </div>
                      </li>
                      
                    </ul>
                    </div>
                  </div>
                  </div>
      </div>
    );
  }
}

export default App;
