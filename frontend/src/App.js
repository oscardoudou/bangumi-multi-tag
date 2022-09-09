import React from 'react';
import './App.css';
import TagCat from './TagCat';
import { Switch, Route } from 'react-router-dom';
import TagSearch from './TagSearch';
import Dialogue from './Dialogue';
import Movie from './Movie';
import SearchBar from './SearchBar';
import SearchHome from './SearchHome'

class App extends React.Component{
  render() {
    return (
      <Switch>
        <Route path="/:cat/tag/" component={TagCat} />
        <Route path="/:cat/tags/" component={TagSearch} />
        <Route path="/dialogue/" component={Dialogue} />
        <Route path="/movie/" component={Movie} />
        <Route path="/" component={SearchHome} />
      </Switch> 
            

    )
  }
}

export default App;
