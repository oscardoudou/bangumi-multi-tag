import React from 'react';
import './App.css';
import TagCat from './TagCat';
import { Switch, Route } from 'react-router-dom';
import TagSearch from './TagSearch';

class App extends React.Component{
  render() {
    return (
      <Switch>
        <Route path="/:cat/tag/" component={TagCat} />
        <Route path="/:cat/tags/" component={TagSearch} />
      </Switch> 
            

    )
  }
}

export default App;
