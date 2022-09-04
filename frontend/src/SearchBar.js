import React from 'react';

import AsyncCreatableSelect from 'react-select/async-creatable';
import { ColourOption, colourOptions } from './data.ts';


const filterColors = (inputValue) => {
      if (!inputValue){
          return null
      }
      console.log('Fetching...')
      let apiUrl = `https://${window.location.host}/api/subjects/?size=20&cat=1&tags=${inputValue}&page=1`
      console.log(`apiUrl: ${apiUrl}`)
      var res = [];
      return fetch(apiUrl)
          .then(response => response.json())
          .then(data => {
          var tag_cloud = data['results']['tag_cloud'];
          console.log(tag_cloud);
          console.log(tag_cloud.length);
          for(var i = 0; i < tag_cloud.length; i++){
              var dict = {};
              dict['value'] = tag_cloud[i][0];
              dict['label'] = tag_cloud[i][0];
              res.push(dict);
          }
          console.log(res);
          return res;
      })
};

const promiseOptions = (inputValue) =>
  new Promise((resolve) => {
    setTimeout(() => {
      resolve(filterColors(inputValue));
    }, 1000);
  });

class SearchBar extends React.Component {
  state =  { inputValue: '' };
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
        loadOptions={promiseOptions}
      />
    );
  }
}
export default SearchBar