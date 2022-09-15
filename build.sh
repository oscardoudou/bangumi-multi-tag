#!/bin/bash
cd frontend/
npm run build
cd ..
# provide yes to bypass overwrite prompt
yes yes | ./manage.py collectstatic 
echo "build done"
sudo systemctl restart gunicorn
echo "restart gunicorn done"
