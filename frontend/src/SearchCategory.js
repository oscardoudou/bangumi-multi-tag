import React from "react";

class SearchCategory extends React.Component{
    constructor(props) {
        super(props);

        this.handleClick = this.handleClick.bind(this)
    }

    handleClick(e){
      e.preventDefault();
      console.log(`e.target.parentNode.value: ${e.target.parentNode.getAttribute('value')}`)
      console.log(`e.target.value: ${e.target.getAttribute('value')}`)
        this.props.liftState({selectValue:  e.target.getAttribute('value')})
    }


    render() {
        return (
        <div>
            <ul id="navMenuNeue" className="clearit">
            <li><a value="anime" className="top chl anime" onClick={this.handleClick}><span value="anime">动画</span></a>
            </li>
            <li><a value="book" className="top chl" onClick={this.handleClick}><span value="book">书籍</span></a>
            </li>
            <li><a value="music" className="top chl" onClick={this.handleClick}><span value="music">音乐</span></a>
            </li>
            <li><a value="game" className="top chl" onClick={this.handleClick}><span value="game">游戏</span></a>
            </li>
            <li><a value="real" className="top chl real" onClick={this.handleClick}><span value="real">三次元</span></a>
            </li>
            </ul>
        </div>
    )
    }

}

export default SearchCategory

