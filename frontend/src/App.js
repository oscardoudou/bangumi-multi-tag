import React from 'react';
import './App.css';
import TagCat from './TagCat';
import { Switch, Route } from 'react-router-dom';
import Footer from './footer';

class App extends React.Component{
  render() {
    return (
      <Switch>
        <Route path="/:cat/tags" component={TagCat} />
        <Route path="/footer" component={Footer} />
      </Switch> 
            

    )
  }
}

export default App;
