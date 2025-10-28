backend
======
`index.html` is subject to changed. If you look closely, the script tag  
in this compiled index.html, it references a compiled js file, which itself is  
subject to changed when `npm run build` again. Currently it is `main.5947a61e.js` under `frontend/build/static/js/` 
This is probably why index.html under public doesn't work, because it doesn't include reference to js file yet. But the index.html  
under fresh built `build/` directory works.  

you may wonder why it still works even though js file built under frontend/build/static/js/ 
is not the same before(main.5947a61e.js), rather something else(main.edc6e718.js).    
Because the js file used is not the one under local dev machine, rather in container.
And inside container, it is pulling code from github frontend repo.   
look close on date the frontend image is built, it is 5 months ago, around the same time
this README first being written. 03-26-23, the day this update being written is 09-02-23. 
```shell
YZs-MacBook-Pro:frontend yz(docker *)$ docker images | grep frontend
frontend                          latest             2f88b83349f9   5 months ago    841MB
YZs-MacBook-Pro:frontend yz(docker *)$ 
```
if this assumption not convincing enough. We could build frontend container again.    
notice the npm run build command is cached.   
Also the output images hash is exactly the one we have on mac.  
```shell
 => CACHED [11/12] RUN npm install                                                                                                                                                                0.0s
 => CACHED [12/12] RUN npm run build                                                                                                                                                              0.0s
 => exporting to image                                                                                                                                                                            0.0s
 => => exporting layers                                                                                                                                                                           0.0s
 => => writing image sha256:2f88b83349f995fbe8858271647256d2865f3b84a66a2544c94bc6b63f092f4f                                                                                                      0.0s
 => => naming to docker.io/library/frontend                                                                                                                                                       0.0s

Use 'docker scan' to run Snyk tests against images to find vulnerabilities and learn how to fix them
YZs-MacBook-Pro:frontend yz(docker *)$ docker images | grep 2f88b8
frontend                          latest             2f88b83349f9   5 months ago    841MB
```

1. commit code to frontend repo  
2. build frontend image   
    ```bash
   DOCKER_BUILDKIT=1 docker build -t frontend --ssh default .
   ```
3. start frontend container  
    ```bash
   docker run -it -v /usr/local/frontend/build/static --name frontend1 frontend /bin/bash
   ```
   this -v option when docker run is replaced by volumes: frontend_build in compose file   
4. copy index.html to docker/backend/(or you could fix the correct static file reference/pointing)   
    ```bash
    (venv) Yichis-MBP:bangumi-multi-tag yz(docker)$ docker cp 0ed20403e66b:/usr/local/frontend/build/index.html docker/backend/
    Successfully copied 2.56kB to /Users/yz/bangumi-multi-tag/docker/backend/
   ```
   probably need to copy to frontend/build/ as well , as compose mount volume at run time would override the backend dockerfile effort
5. build backend image  
6. start backend, nginx container

as you can see, if there is no step 4, there is really no dependency order. you can build which ever image first and run.

## update 06-08

### Components
- **Nginx**: 
  - Serves static files (HTML, JS, CSS)
  - Handles SSL termination
  - Routes API requests to backend
- **Gunicorn**: 
  - Process manager for Django
  - Handles concurrent requests
  - Provides security and performance
- **Django**: 
  - Handles API requests only
  - Manages business logic
  - Database operations

### Benefits
- Better performance through proper static file serving
- Improved scalability with clear separation of concerns
- More efficient request handling
- Better security through proper process management


## update 10-27
due to build in workflow timeout a lot. 

instead of  `docker build -f docker/backend/Dockerfile -t backend . ` locally or rely on github workflow to build from 
ubuntu images from scratch, we create a base image : backend-base, which is relative static compare to rest of the
 Dockerfile logic.

 And we replace the step now moved to base image with 
 ```
 FROM ychz/backend-base:latest
 ```

build base image

```sql
docker build -f docker/base/Dockerfile -t ychz/backend-base:latest .
```

push base image, so we have it in dockerhub
```sql
$ docker push ychz/backend-base:latest
```