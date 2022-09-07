import React from 'react';
import AsyncCreatableSelect from 'react-select/async-creatable';
import debounce from "debounce-promise";

class SearchBar extends React.Component {
  state =  { inputValue: '' };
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
  render() {
    return (
      <AsyncCreatableSelect
        isMulti
        cacheOptions
        defaultOptions
        loadOptions={this.debouncedLoadOptions}
      />
    );
  }
}
export default SearchBar