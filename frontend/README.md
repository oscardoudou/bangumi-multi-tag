Frontend code change chore:

<img width="613" alt="image" src="https://user-images.githubusercontent.com/17885952/179270890-63d591f2-d337-4699-be6c-18406367d2d6.png">

1. add which url to which page route in django `urls.py`
    
    otherwise you get 
    
    <img width="860" alt="image" src="https://user-images.githubusercontent.com/17885952/179270906-2a49f106-d92b-47ca-bacc-ad284c0631a0.png">
    
    <img width="797" alt="image" src="https://user-images.githubusercontent.com/17885952/179270925-7c1edb8e-c8d8-4adb-a1e3-79f7cca2ba14.png">
    
    now you should get an empty page, bc that’s what index.html is, an empty page with a empty root div
    
2. add your frontend route to react app and you actual logic for the new page you want to add
    
    <img width="674" alt="image" src="https://user-images.githubusercontent.com/17885952/179270946-9727e001-2a15-400a-a15b-b2aa296926cc.png">
    
    <img width="676" alt="image" src="https://user-images.githubusercontent.com/17885952/179270963-c8b3ac9f-da7d-4101-9459-117cf6be4f1a.png">
    
3. build react app for production again
    
    ```shell
    cd frontend/
    npm run build
    ```
    
4. make sure django static have the new frontend change(in this case only new js)
    
    `./manage.py collectstatic`
    
5. restart the gunicorn 
    
    `gunicorn --bind 192.168.33.10:8000 bgm.wsgi:application`

# Elasticsearch Connector
```shell
npm install --save @elastic/react-search-ui
npm install --save @elastic/search-ui-elasticsearch-connector
```

# to visit kibana from host machine
change `server.host: "0.0.0.0"` in `/etc/kibana/kibana.yml` 


# Getting Started with Create React App

This project was bootstrapped with [Create React App](https://github.com/facebook/create-react-app).

## Available Scripts

In the project directory, you can run:

### `npm start`

Runs the app in the development mode.\
Open [http://localhost:3000](http://localhost:3000) to view it in your browser.

The page will reload when you make changes.\
You may also see any lint errors in the console.

### `npm test`

Launches the test runner in the interactive watch mode.\
See the section about [running tests](https://facebook.github.io/create-react-app/docs/running-tests) for more information.

### `npm run build`

Builds the app for production to the `build` folder.\
It correctly bundles React in production mode and optimizes the build for the best performance.

The build is minified and the filenames include the hashes.\
Your app is ready to be deployed!

See the section about [deployment](https://facebook.github.io/create-react-app/docs/deployment) for more information.

### `npm run eject`

**Note: this is a one-way operation. Once you `eject`, you can't go back!**

If you aren't satisfied with the build tool and configuration choices, you can `eject` at any time. This command will remove the single build dependency from your project.

Instead, it will copy all the configuration files and the transitive dependencies (webpack, Babel, ESLint, etc) right into your project so you have full control over them. All of the commands except `eject` will still work, but they will point to the copied scripts so you can tweak them. At this point you're on your own.

You don't have to ever use `eject`. The curated feature set is suitable for small and middle deployments, and you shouldn't feel obligated to use this feature. However we understand that this tool wouldn't be useful if you couldn't customize it when you are ready for it.

## Learn More

You can learn more in the [Create React App documentation](https://facebook.github.io/create-react-app/docs/getting-started).

To learn React, check out the [React documentation](https://reactjs.org/).

### Code Splitting

This section has moved here: [https://facebook.github.io/create-react-app/docs/code-splitting](https://facebook.github.io/create-react-app/docs/code-splitting)

### Analyzing the Bundle Size

This section has moved here: [https://facebook.github.io/create-react-app/docs/analyzing-the-bundle-size](https://facebook.github.io/create-react-app/docs/analyzing-the-bundle-size)

### Making a Progressive Web App

This section has moved here: [https://facebook.github.io/create-react-app/docs/making-a-progressive-web-app](https://facebook.github.io/create-react-app/docs/making-a-progressive-web-app)

### Advanced Configuration

This section has moved here: [https://facebook.github.io/create-react-app/docs/advanced-configuration](https://facebook.github.io/create-react-app/docs/advanced-configuration)

### Deployment

This section has moved here: [https://facebook.github.io/create-react-app/docs/deployment](https://facebook.github.io/create-react-app/docs/deployment)

### `npm run build` fails to minify

This section has moved here: [https://facebook.github.io/create-react-app/docs/troubleshooting#npm-run-build-fails-to-minify](https://facebook.github.io/create-react-app/docs/troubleshooting#npm-run-build-fails-to-minify)
