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
        this.cat = props.match.params.cat
        this.query = props.location.search.substring(2)
          // this.fetchTask = this.fetchTask.bind(this)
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
      let query = this.query
      let apiUrl = `http://localhost:1000/api/subjects/?cat=${catId}&tags=${query}&size=20`
      console.log(apiUrl)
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
            <div>
            <div id="wrapperNeue" className="wrapperNeue">
            <Header />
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
                              let subject_id = subject.url.substring(subject.url.lastIndexOf('/') + 1)
                              let has_rank = subject.ranking != null ? true : false
                              let even_odd = index % 2 == 0 ? 'even' : 'odd'
                              let rating_round = Math.round(subject.rating*100)/100
                              let star_level = Math.round(subject.rating)
                              let lt_10 = subject.votes < 10 ? true : false

                              return(

                                <li id={'item_'+subject_id} className={"item "+ even_odd+ " clearit"}>
                                <a href={'/subject/'+subject_id} className="subjectCover cover ll">
                                <span className="image">
                                  <img
                                      src="//lain.bgm.tv/pic/cover/c/6c/f7/7062_fO7hv.jpg"
                                      className="cover"/>
                                </span>
                                <span className="overlay"></span>
          
                                </a>
                                <div className="inner">
                                  <h3>
                                    <a href={'/subject/'+subject_id} className="l">{subject.name}</a>
                                    <small className="grey">{subject.name}</small>
                                  </h3>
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
                  </div>
            </div>
            <Footer />
            </div>
            <Dock/>
            </div>
        )
    }
}

export default TagSearch