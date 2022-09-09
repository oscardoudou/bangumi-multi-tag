import React from 'react';
import AsyncCreatableSelect from 'react-select/async-creatable';
import debounce from "debounce-promise";
import {withRouter} from "react-router-dom";

class SearchBar extends React.Component {

  state =  { inputValue: '' , selectOptions: null};
    stateRef = React.createRef()

   fetchOptions = (inputValue) => {
      if (!inputValue){
          // if no input at all, current no suggestion
          return null
      }
      console.log('Fetching tags based on prefix')
      let apiUrl = `https://${window.location.host}/api/tags/?size=10&cat=2&prefix=${inputValue}`
      console.log(`apiUrl: ${apiUrl}`)
      var res = [];
      return fetch(apiUrl)
          .then(response => response.json())
          .then(data => {
          var suggestion = data['results'];
          console.log(suggestion);
          console.log(suggestion.length);
          for(var i = 0; i < suggestion.length; i++){
              var dict = {};
              dict['value'] = suggestion[i]['name'];
              dict['label'] = suggestion[i]['name'];
              dict['count'] = suggestion[i]['count'];
              res.push(dict);
          }
          console.log(res);
          return res;
      })
};

 promiseOptions = (inputValue) =>
  new Promise((resolve) => {
      resolve(this.fetchOptions(inputValue));
  });

 debouncedLoadOptions = debounce((searchTerm, callback) => {
    return this.promiseOptions(searchTerm)
}, 250, {trailing: true})

  handleInputChange = (newValue) => {
    const inputValue = newValue.replace(/\W/g, '');
    this.setState({ inputValue });
    return inputValue;
  };
  handleChange = (e) => {
      var tags = []
      for(var i = 0; i < e.length; i++){
          console.log(e[i]['value'])
          tags.push(e[i]['value'])
      }
      let multiTags = tags.join(' ')
      console.log(multiTags)
      this.setState({selectOptions: multiTags})
      //https://stackoverflow.com/questions/30782948/why-does-calling-react-setstate-method-not-mutate-the-state-immediately
      console.log(this.state.selectOptions)
  }
  handleSubmit = (e) => {
      console.log(this.state.selectOptions)
      this.props.history.push('/'+this.stateRef.current+'/tags/?q='+this.state.selectOptions)
  }
  render() {
    console.log(`this.props.cat: ${this.props.cat}`)
      this.stateRef.current = this.props.cat
      console.log(`this.stateRef.current :${this.stateRef.current}`)
    return (
    <div>
    {/*<div hidden={true}>{this.props.cat}</div>*/}
    <form id="tagSearch" name="tagSearch" onSubmit={this.handleSubmit} method="GET">
      <AsyncCreatableSelect
        isMulti
        cacheOptions
        defaultOptions
        loadOptions={this.debouncedLoadOptions}
        onChange={this.handleChange}
      />
        <input type="submit" value="Search" className="btnPink"/>
    </form>
    </div>
    );
  }
}
export default withRouter(SearchBar)