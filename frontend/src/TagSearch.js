import React from 'react';
import Header from "./header";
import Footer from "./footer";
import Dock from "./dock";

class TagSearch extends React.Component{
    constructor(props){
        super(props);
          this.state = {
              subjects: [],
              tag_cloud: [],
              total_results: 0,
              total_pages: 0,
              page_number: 1,
              has_next_page: false,
          }
        console.log(`props.location.search: ${props.location.search}`)
        this.cat = props.match.params.cat
        this.query = props.location.search
          // this.fetchTask = this.fetchTask.bind(this)
        const query_string = new URLSearchParams(this.query)
        console.log(`query_string: ${query_string}`)
        this.tags = query_string.get('q')
        this.page = query_string.get('page') == null ? 1 : query_string.get('page')
        console.log(`tags: ${this.tags}`)
        //default page to 1
        console.log(`page: ${this.page}`)
          
    }
  
    componentDidMount(){
      this.fetchTask()
    }
    getCatId(cat){
        if(cat == 'book') return 1;
        else if(cat == 'anime') return 2;
        else if(cat == 'music') return 3;
        else if(cat == 'game') return 4;
        else if (cat == 'real') return 6;
      }
  
    fetchTask(){
      console.log('Fetching...')
      let catId = this.getCatId(this.cat)
      let apiUrl = `http://localhost:1000/api/subjects/?size=20&cat=${catId}&tags=${this.tags}&page=${this.page}`
      console.log(`apiUrl: ${apiUrl}`)
      fetch(apiUrl)
      .then(response => response.json())
      .then(data => {
          this.setState({
            subjects: data['results']['subjects'],
            tag_cloud: data['results']['tag_cloud'],
            total_results: data['total_results'],
            total_pages: data['total_pages'],
            page_number: data['page_number'],
            has_next_page: data['has_next_page'],
          })
          console.log(this.state.subjects)
          console.log(this.state.tag_cloud)
      })
    }




    render(){
        var subjects = this.state.subjects
        var tag_cloud = this.state.tag_cloud
        var total_pages = this.state.total_pages
        var page_number = this.state.page_number
        var next_page_number = page_number === total_pages ? 1 : parseInt(page_number) + 1 
        let tags = this.tags
        if (subjects.length == 0) {
            console.log('retrieved subjects length is 0')
            return (
            
            <div id="wrapperNeue" className="wrapperNeue">
                <Header />
            </div>
    
            )
        }
        console.log('should only be called once')

        return (
            <>
            <div id="wrapperNeue" className="wrapperNeue">
            <Header />
            <div id="main" class="png_bg">
            <div id="header">
            <h1>{"动画标签:" + decodeURIComponent(tags)}</h1>
            </div>
            <div className="columns clearit">

                <div id="columnSubjectBrowserA" className="column">
                  <div id="browserTools" className="clearit">
                    <a href="/anime/tag/%E9%87%8C%E7%95%AA/?sort=rank"
                       className="l">按排名排序</a>
                        ·
                    <a href="/anime/tag/%E9%87%8C%E7%95%AA/?sort=date"
                      className="l">按日期排序</a>
                       · 
                    <a href="/anime/tag/%E9%87%8C%E7%95%AA/?sort=title"
                      className="l">按名称排序</a>
  
                    <ul id="browserTypeSelector" className="browserTypeSelector">
                      <li><a href="#"
                             id="list_selector"><span>精简</span></a></li>
                      <li><a href="#" id="full_selector"
                             className="active"><span>列表</span></a></li>
                      <li><a href="#"
                             id="grid_selector"><span>网格</span></a></li>
                    </ul>
                    </div>
                    <div className="section">
                      <ul id="browserItemList" className="browserFull">

                      {
                          subjects.map(function(subject, index){
                              let subject_id = subject.id
                              let has_rank = subject.ranking != null ? true : false
                              let even_odd = index % 2 == 0 ? 'even' : 'odd'
                              let rating_round = Math.round(subject.rating*100)/100
                              let star_level = Math.round(subject.rating)
                              let lt_10 = subject.votes < 10 ? true : false
                              let has_name_cn = subject.name_cn === "" ? false : true
                              let has_img_url = subject.img_url === "" ? false : true
                              return(

                                <li id={'item_'+subject_id} className={"item "+ even_odd+ " clearit"}>
                                <a href={'/subject/'+subject_id} className="subjectCover cover ll">
                                <span className="image">
                                  <img
                                      src={has_img_url ? subject.img_url : '//bangumi.tv/img/no_img.gif'}
                                      className="cover"/>
                                </span>
                                <span className="overlay"></span>
          
                                </a>
                                <div className="inner">
                                {                                  
                                    has_name_cn ?
                                    (<h3>       
                                        <a href={'/subject/'+subject_id} className="l">{subject.name_cn}</a>
                                        <small className="grey">{subject.name}</small>
                                    </h3>)
                                    : 
                                    (<h3>  
                                        <a href={'/subject/'+subject_id} className="l">{subject.name}</a>
                                    </h3>)
                                }
                                {
                                has_rank ?
                                  (<span className="rank"><small>Rank </small>{subject.ranking}</span>)
                                  : <></>
                                }
                                  <p className="info tip">
                                    {new Date(subject.release_date).toLocaleDateString("zh-CN")}</p>
                                  <p className="rateInfo">
                                    <span className="starstop-s"><span
                                        className={"starlight stars"+star_level}></span></span> <small
                                      className="fade">{rating_round}</small> 
                                {
                                lt_10 ?
                                <span className="tip_j">(少于10人评分)</span>
                                :
                                <span className="tip_j">{'('+subject.votes+'人评分)'}</span>
                                }
                                  </p>
          
          
                                </div>
                              </li>
                              )
                          })
                      }

                    </ul>
                    </div>
                    <div id="multipage"><div className="page_inner">
                    {   
                        [...Array(Math.min(10, total_pages)+1).keys()].slice(1).map(function(index){
                            return (
                                (
                                    index == page_number ?
                                    <strong className="p_cur">{index}</strong> :
                                    <a href={"?q="+tags+"&page="+index} className="p">{index}</a>
                                )
                            )
                        })
                    }
                    {/* todo should be disable when reach end */}
                    <a href={"?q="+tags+"&page="+next_page_number} className="p">››</a>
                    {/* todo should be disable when reach end*/}
                    <a href={"?q="+tags+"&page="+total_pages} className="p">›|</a>
                    <a className="p_pages" style={{padding: '0px'}}>
                        <input className="inputtext" style={{width: '30px'}} type="text" name="custompage" onkeydown="if(event.keyCode==13) {window.location='?page='+this.value + ''; return false;}" />
                    </a>
                    <span className="p_edge">(&nbsp;{page_number}&nbsp;/&nbsp;{total_pages}&nbsp;)</span>
                    </div></div>
                  </div>
                  <hr className="board" />
                      
            
                  <div id="columnSubjectBrowserB" class="column">	
    <div class="sideInner">
        <h2 class="subtitle">标签搜索</h2>
        <ul class="grouped clearit">
            <li>
            	<form id="tagSearch" name="tagSearch" action="/search/tag" method="POST">
            	<div class="inner clearit">
            		<select name="cat" id="siteSearchSelect" class="form">
            		<option value="2"  selected="selected">动画</option>
            		<option value="1" >书籍</option>
            		<option value="4" >游戏</option>
            		<option value="3" >音乐</option>
            		<option value="6" >三次元</option>		
            		</select> 
            	    <input type="text" name="search_text" size="19" class="inputtext" />
            	    <div class="search">
                	    <input type="submit" value="搜索" class="btnPink" />
            	    </div>
                </div>
            	</form>                
            </li>
        </ul>
    
        <h2 class="subtitle">标签</h2>
        <ul class="grouped clearit">
            <li><a href="/anime/tag/%E9%87%8C%E7%95%AA" class="l focus"><span>动画</span></a></li>
            <li><a href="/book/tag/%E9%87%8C%E7%95%AA" class="l"><span>书籍</span></a></li>
            <li><a href="/music/tag/%E9%87%8C%E7%95%AA" class="l"><span>音乐</span></a></li>
            <li><a href="/game/tag/%E9%87%8C%E7%95%AA" class="l"><span>游戏</span></a></li>
            <li><a href="/real/tag/%E9%87%8C%E7%95%AA" class="l"><span>三次元</span></a></li>
        </ul>
    
        <h2 class="subtitle">时间</h2>
<ul id="airTimeMenu" class="grouped clearit">
    <li id="futureAirTime"><a href="javascript:void(0)" class="l">来年们</a></li>
    <li class="airYear"><a href="/anime/tag/%E9%87%8C%E7%95%AA/airtime/2022" class="l">2022年</a></li>
<li class="airYear"><a href="/anime/tag/%E9%87%8C%E7%95%AA/airtime/2021" class="l">2021年</a></li>
<li class="airYear"><a href="/anime/tag/%E9%87%8C%E7%95%AA/airtime/2020" class="l">2020年</a></li>
<li class="airYear"><a href="/anime/tag/%E9%87%8C%E7%95%AA/airtime/2019" class="l">2019年</a></li>
<li class="airYear"><a href="/anime/tag/%E9%87%8C%E7%95%AA/airtime/2018" class="l">2018年</a></li>
<li class="airYear"><a href="/anime/tag/%E9%87%8C%E7%95%AA/airtime/2017" class="l">2017年</a></li>
<li class="airYear"><a href="/anime/tag/%E9%87%8C%E7%95%AA/airtime/2016" class="l">2016年</a></li>
<li class="airYear"><a href="/anime/tag/%E9%87%8C%E7%95%AA/airtime/2015" class="l">2015年</a></li>
<li class="airYear"><a href="/anime/tag/%E9%87%8C%E7%95%AA/airtime/2014" class="l">2014年</a></li>
<li class="airYear"><a href="/anime/tag/%E9%87%8C%E7%95%AA/airtime/2013" class="l">2013年</a></li>
    <li id="pastAirTime"><a href="javascript:void(0)" class="l">往年们</a></li>
</ul>                  
        <h2 class="subtitle">拼音筛选</h2> 
<ul class="grouped clearit">
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=a" class="l">A</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=b" class="l">B</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=c" class="l">C</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=d" class="l">D</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=e" class="l">E</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=f" class="l">F</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=g" class="l">G</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=h" class="l">H</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=i" class="l">I</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=j" class="l">J</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=k" class="l">K</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=l" class="l">L</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=m" class="l">M</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=n" class="l">N</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=o" class="l">O</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=p" class="l">P</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=q" class="l">Q</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=r" class="l">R</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=s" class="l">S</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=t" class="l">T</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=u" class="l">U</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=v" class="l">V</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=w" class="l">W</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=x" class="l">X</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=y" class="l">Y</a></li>
<li><a href="/anime/tag/%E9%87%8C%E7%95%AA/?orderby=z" class="l">Z</a></li>
</ul>        
        <h2 class="subtitle">更多</h2> 
        <ul class="grouped clearit">
        <li><a href="/anime/tag" class="l">浏览全部动画标签</a></li>
        <li><a href="/anime/browser" class="l">浏览全部动画</a></li>        
        </ul>
    </div>   	

                    </div>
            </div>
            <Footer />
            </div>
            </div>
            <div class="f"></div>
            <Dock/>
            </>
        )
    }
}

export default TagSearch