```plaintext
Test endpoint to verify session authentication

GET /api/test/auth/
HTTP 200 OK
Allow: OPTIONS, GET
Content-Type: application/json
Vary: Accept

{
    "authenticated": true,
    "django_user_id": 3,
    "username": "628746",
    "message": "Session authentication working!"
}

```

```plaintext
Test endpoint to verify token access

GET /api/test/token/
HTTP 200 OK
Allow: OPTIONS, GET
Content-Type: application/json
Vary: Accept

{
    "authenticated": true,
    "user_id": 628746,
    "has_valid_token": true,
    "token_expires_at": "2025-08-10T16:14:57.484350+00:00",
    "message": "Token access working!"
}
```

### hand draw flow

when user hit https://bgm.tv/oauth/authorize?client_id=bgm15205ecc1c26e8e09&response_type=code

and click authorize, it redirect to https://ea82058ce9cf.ngrok-free.app/api/oauth/callback/
which hit url pattern api/oauth/callback and oauth_callback method handle the request

it get the code for request either `request.GET` or `request.query_params[’code’]` ,

then it use the code to call [bgm.tv/oauth/access_token](http://bgm.tv/oauth/access_token) and get a access_token along with bgm_user_id back

django use the response data(bgm_user_id, token etc) to create a UserAuthToken(oauth_user_oauth_token) model. 

then we create a django authUser(auth_user) with bgm_user_id if we haven’t yet. 

then we link the UserAuthToken model with authUser model just created with authUser user_id

at this point, we log this user in, meaning we create a django session for him and django session middleware will intercept the request and add setCookie attribute with sessionId in response, 

we return bgm_user in api response. now callback finish

when user get the response, they see the setCookie will start include the sessionId in anySubsequent request

now then user make request again, the sessionId is included in request cookie. 
we extract the user_id from session, instead of manually code that way(request → sessionId→ look up session→ decode session_data→ get user_id), we simply call request.user which would be the authUser model corresponding the user_id in session , in which user_id is embedded in session_data of django_session record for the sessionId we received in cookie.

```sql
bgm-# ;
           session_key            |                                                                                                            session_data                                                                                                             |          expire_date          
----------------------------------+-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+-------------------------------
 2ft3dvs0pvz54zvgfi6hntceyx1in4np | .eJxVjMsOwiAUBf-FtSG8KuDSfb-BcB9I1dCktCvjv2uTLnR7Zua8RMrbWtPWeUkTiYsw4vS7QcYHtx3QPbfbLHFu6zKB3BV50C7Hmfh5Pdy_g5p7_daglI3Fa-88o9foIBoyjgtACNpZzBgGe-ZCQINSCjUhuKhV0RksOPH-AOaLOEY:1uiPyh:sn6xEHSAz0sMe4Voi0pajy6S4jtKAP_VgY4rmPWHP-M | 2025-08-17 00:05:43.729536-04
 2bi6y70yi0odimioqh4q0hgkl8799up6 | .eJxVjE0OwiAYBe_C2hAoVMCl-56BfD8gVQNJaVfGu2uTLnT7Zua9RIRtLXHraYkzi4sw4vS7IdAj1R3wHeqtSWp1XWaUuyIP2uXUOD2vh_t3UKCXb41KmZCddtYlcposhoEHmzKi99oaAvKjOafMyKNSijQT2qBV1oAGrXh_AOckOEc:1uibMP:ykmXqsIb5WRdP3HRNkb_JSXjmRhm4rrZaW5N6vsTkU0 | 2025-08-17 12:14:57.625406-04
(2 rows)

```

I’m still not sure how *request*.user.is_authenticated works, please advise the meaning of is_authenticated here is it session present is enough or session need not to be expired as well

since we get the AuthUser model from request.user we also have the bgm_user_id , so we could look up the UserOauthToken and see if access_token is still valid.

> cursor says
> 
> - **Session = Authentication state** (Django handles this)
> - **Token = API access credentials** (You handle this)
> 
> The beauty of this design is that users stay "logged in" (session valid) even if their OAuth token expires, and you can seamlessly refresh tokens without requiring re-authentication.
>

but the seemless token refresh is still bound my session expiration time(2 weeks for now).