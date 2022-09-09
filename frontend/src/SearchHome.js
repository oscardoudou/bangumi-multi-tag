import React from 'react'
import SearchCategory from './SearchCategory'
import SearchBar from "./SearchBar";

class SearchHome extends React.Component{
    constructor(props) {
        super(props);
        this.state = {
            //this guarantee if user not select a category in SearchCategory
            //it will pick search anime by default
            selectValue: 'anime'
        }
    }

    handleSelectValue = state => {
        this.setState(state);
    }

    render() {
        return (
            <div>
                <SearchCategory liftState={this.handleSelectValue}/>
                <SearchBar cat={this.state.selectValue}/>
            </div>
        );
    }
}

export default SearchHome