import React from 'react'
import SearchCategory from './SearchCategory'
import SearchBar from "./SearchBar";

class SearchHome extends React.Component{
    constructor(props) {
        super(props);
        this.state = {
            selectValue: ''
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