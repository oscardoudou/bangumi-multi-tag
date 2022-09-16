import React from 'react';
import './App.css';
import TagCat from './TagCat';
import {Switch, Route} from 'react-router-dom';
import TagSearch from './TagSearch';
import Dialogue from './Dialogue';
import Movie from './Movie';
import SearchHome from './SearchHome'
import Help from "./Help";
import About from "./About";

function App(){
    return (
      <Switch>
        <Route path="/:cat/tag/" component={TagCat} />
        <Route path="/:cat/tags/" component={(props) => <TagSearch {...props} key={window.location.href}/>} />
        <Route path="/dialogue/" component={Dialogue} />
        <Route path="/movie/" component={Movie} />
        <Route path="/help" component={Help} />
        <Route path="/about" component={About} />
        <Route path="/" component={SearchHome} />
      </Switch>
    )
}

export default App;
