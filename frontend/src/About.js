import React from 'react'
import NavBar from "./Navbar";
import Dock from "./dock";


class About extends React.Component{

    render() {
        return (
            <div id="wrapperNeue" className="wrapperNeue">
            <NavBar/>
                <div id="main" className="png_bg">
                    <div className="columns clearit">
                        <div className="column">
                            <br/>
                            <div>
                            <h2>关于</h2>
                            </div>
                            <br/>
                            <ul>
                                <li>cityhunter.me is meant to help you hunt ACGN content that you are passionate about.</li>
                                <br/>
                                <li>上面这句话用中文说太尬了，英语的话打出来不脸红</li>
                            </ul>
                            <br/>
                            <div>
                            <h2>初衷</h2>
                            </div>
                            <br/>
                            <ul>
                                <li>今年三月前后，我一直在用现行的多标签搜索，特征条目突然搜不出来了，所以一开始主要是为了解决下自己的需求</li>
                                <br/>
                                <li>之后自己做了才发现，更新数据存档这种事月更都是不可能的，所以就想着能自动更新数据就好了</li>
                            </ul>
                            <br/>
                            <div>
                            <h2>反馈</h2>
                            </div>
                            <br/>
                            <ul>
                                <li>搜索速度目前不是很快，还有很多功能需要完善，甚至有的可能有bug，希望各位站内积极反馈</li>
                                <br/>
                                <li>或者 Email <a class='l' href='mailto:cityhunterdotme@gmail.com'>cityhunterdotme@gmail.com</a></li>
                            </ul>
                        </div>
                    </div>
                </div>
                <div className="f"></div>
                <Dock/>
            </div>
        );
    }
}

export default About