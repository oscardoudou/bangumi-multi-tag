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

# connect search ui with on-premise elasticsearch instance
This step may not sound difficult, but it takes me 3 days to figure out that 
https on TLS doesn't work on on-premise **localhost** elasticssearch instance

Instead, simply follow the tutorials https://docs.elastic.co/search-ui/tutorials/elasticsearch

use http instead of https, which means not enable any level of security:

minimal security(user authentication): 

https://www.elastic.co/guide/en/elasticsearch/reference/7.17/security-minimal-setup.html

basic security(TLS secure inter-node communication): 

https://www.elastic.co/guide/en/elasticsearch/reference/7.17/security-basic-setup.html

basic security plus https(TLS between client and server):

https://www.elastic.co/guide/en/elasticsearch/reference/7.17/security-basic-setup-https.html

# elasticsearch config sample
```yaml
# ======================== Elasticsearch Configuration =========================
#
# NOTE: Elasticsearch comes with reasonable defaults for most settings.
#       Before you set out to tweak and tune the configuration, make sure you
#       understand what are you trying to accomplish and the consequences.
#
# The primary way of configuring a node is via this file. This template lists
# the most important settings you may want to configure for a production cluster.
#
# Please consult the documentation for further information on configuration options:
# https://www.elastic.co/guide/en/elasticsearch/reference/index.html
#
# ---------------------------------- Cluster -----------------------------------
#
# Use a descriptive name for your cluster:
#
cluster.name: dialogue
#
# ------------------------------------ Node ------------------------------------
#
# Use a descriptive name for the node:
#
node.name: node-1
#
# Add custom attributes to the node:
#
#node.attr.rack: r1
#
# ----------------------------------- Paths ------------------------------------
#
# Path to directory where to store the data (separate multiple locations by comma):
#
path.data: /var/lib/elasticsearch
#
# Path to log files:
#
path.logs: /var/log/elasticsearch
#
# ----------------------------------- Memory -----------------------------------
#
# Lock the memory on startup:
#
#bootstrap.memory_lock: true
#
# Make sure that the heap size is set to about half the memory available
# on the system and that the owner of the process is allowed to use this
# limit.
#
# Elasticsearch performs poorly when the system is swapping the memory.
#
# ---------------------------------- Network -----------------------------------
#
# By default Elasticsearch is only accessible on localhost. Set a different
# address here to expose this node on the network:
#
network.host: 0.0.0.0
#
# By default Elasticsearch listens for HTTP traffic on the first free port it
# finds starting at 9200. Set a specific HTTP port here:
#
#http.port: 9200
#
# For more information, consult the network module documentation.
#
# --------------------------------- Discovery ----------------------------------
#
# Pass an initial list of hosts to perform discovery when this node is started:
# The default list of hosts is ["127.0.0.1", "[::1]"]
#
#discovery.seed_hosts: ["host1", "host2"]
#
discovery.type: single-node
# Bootstrap the cluster using an initial set of master-eligible nodes:
#
#cluster.initial_master_nodes: ["node-1", "node-2"]
#
# For more information, consult the discovery and cluster formation module documentation.
#
# ---------------------------------- Various -----------------------------------
#
# Require explicit names when deleting indices:
#
#action.destructive_requires_name: true
#
# ---------------------------------- Security ----------------------------------
#
#                                 *** WARNING ***
#
# Elasticsearch security features are not enabled by default.
# These features are free, but require configuration changes to enable them.
# This means that users don’t have to provide credentials and can get full access
# to the cluster. Network connections are also not encrypted.
#
# To protect your data, we strongly encourage you to enable the Elasticsearch security features. 
# Refer to the following documentation for instructions.
#
# https://www.elastic.co/guide/en/elasticsearch/reference/7.16/configuring-stack-security.html
# failed scenario 1
# https://www.elastic.co/guide/en/elasticsearch/reference/7.17/security-basic-setup-https.html 
## minimal security
#xpack.security.enabled: true
## basic security
#xpack.security.transport.ssl.enabled: true
#xpack.security.transport.ssl.verification_mode: certificate 
#xpack.security.transport.ssl.client_authentication: required
#xpack.security.transport.ssl.keystore.path: elastic-certificates.p12
#xpack.security.transport.ssl.truststore.path: elastic-certificates.p12
## basic security plus https
#xpack.security.http.ssl.enabled: true
#xpack.security.http.ssl.keystore.path: http.p12
# failed scenario 2
# https://discuss.elastic.co/t/curl-against-an-encrypted-elasticsearch-instance-with-certificate-verification/251503/2
#xpack.security.enabled: true
#xpack.security.transport.ssl.enabled: true
#xpack.security.http.ssl.enabled: true
#xpack.security.http.ssl.key: certs/node.key
#xpack.security.http.ssl.certificate: certs/node.crt
#xpack.security.http.ssl.certificate_authorities: ["certs/ca.crt"]
#xpack.security.transport.ssl.key: certs/node.key
#xpack.security.transport.ssl.certificate: certs/node.crt
#xpack.security.transport.ssl.certificate_authorities: ["certs/ca.crt"]

http.cors.allow-origin: "*"
http.cors.enabled: true
http.cors.allow-credentials: true
http.cors.allow-methods: OPTIONS, HEAD, GET, POST, PUT, DELETE
http.cors.allow-headers: X-Requested-With, X-Auth-Token, Content-Type, Content-Length, Authorization, Access-Control-Allow-Headers, Accept, x-elastic-client-meta
# below doesn't work bc I stupidly forget to paste some header
#http.cors.enabled : true
#http.cors.allow-origin: "*"
#http.cors.allow-methods: OPTIONS, HEAD, GET, POST, PUT, DELETE
#http.cors.allow-headers: X-Requested-With,X-Auth-Token,Content-Type,Content-Length
#http.cors.allow-credentials: true

```
<img width="1044" alt="image" src="https://user-images.githubusercontent.com/17885952/187830781-79857e98-7439-40a7-b33d-a369c5d61dc1.png">

# Search Page
- [X] point domain root url to searchbar page instead of django API root
- [X] create SearchBar using `react-select` bc of its multi creatable option support, and of course async
- [X] connect search bar to a random backend and tweak the api result to fit option "value & label" pattern
- [X] provide search prefix matched result from actual tag /list api
- [X] use `debounce` to wait user input stop after predefined time
- [X] fix bug that only matching second last keystroke outcome  using `debounce-promise`
- [x] wrap searchbox in a form and connect to TagSearch on submit or enter
- [x] improve TagSearch by adding removable tag filter button, any removal will trigger search again
- [X] able to search different categories not just anime, create SearchCategory and SearchHome
- [X] abel to get tag suggestion from different categories 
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
