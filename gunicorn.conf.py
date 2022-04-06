import multiprocessing

bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1
accesslog = "/var/log/django/bangumi-multi-tag/gunicorn.access.log"
errorlog = "/var/log/django/bangumi-multi-tag/gunicorn.error.log"
loglevel = "info"