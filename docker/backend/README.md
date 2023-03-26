backend
======
`index.html` is subject to changed. If you look closely, the script tag  
in this compiled index.html, it references a compiled js file, which itself is  
subject to changed when `npm run build` again. Currently it is `main.5947a61e.js` under `frontend/build/static/js/` 
This is probably why index.html under public doesn't work, because it doesn't include reference to js file yet. But the index.html  
under fresh built `build/` directory works.  
