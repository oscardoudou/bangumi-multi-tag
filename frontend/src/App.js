import React from 'react';
import './App.css';
import TagCat from './TagCat';
import {Switch, Route, Router} from 'react-router-dom';
import TagSearch from './TagSearch';
import Dialogue from './Dialogue';
import Movie from './Movie';
import SearchHome from './SearchHome'
import { createBrowserHistory } from 'history';

const history = createBrowserHistory();

function App(){
    return (
    <Router history={history}>
      <Switch>
        <Route path="/:cat/tag/" component={TagCat} />
        <Route path="/:cat/tags/" component={(props) => <TagSearch {...props} key={window.location.href}/>} />
        <Route path="/dialogue/" component={Dialogue} />
        <Route path="/movie/" component={Movie} />
        <Route path="/" component={SearchHome} />
      </Switch> 
    </Router>
    )
}

export default App;
