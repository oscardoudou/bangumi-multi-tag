# SQL Query Logging - Temporary Debug Changes

**⚠️ DO NOT COMMIT THESE CHANGES**

These are temporary changes to enable SQL query logging for debugging. Revert before committing.

## Changes in `bgm/settings.py`

### 1. Enable DEBUG Mode

**Location:** Around line 29

**Change:**
```python
# SECURITY WARNING: don't run with debug turned on in production!
# Temporarily set to True to enable SQL query logging
DEBUG = True
```

**Revert to:**
```python
DEBUG = False
```

### 2. Add SQL Query Logging Configuration

**Location:** In `LOGGING['loggers']` dictionary (around line 187)

**Add:**
```python
'django.db.backends': {
    'level': 'DEBUG',
    'handlers': ['file'],
    'propagate': False
},
'django.db.backends.postgresql': {
    'level': 'DEBUG',
    'handlers': ['file'],
    'propagate': False
},
```

### 3. Handle Optional django_extensions

**Location:** At the end of file (around line 309)

**Change:**
```python
STATIC_ROOT = os.path.join(BASE_DIR, 'static/')
if DEBUG:
    try:
        import django_extensions
        INSTALLED_APPS = INSTALLED_APPS + ['django_extensions',]
    except ImportError:
        # django_extensions not installed, skip it
        pass
```

## Usage

1. Apply changes above
2. Restart container: `docker-compose restart bgm-backend`
3. View logs: `docker-compose exec bgm-backend tail -f app.log`

## Revert

Set `DEBUG = False` before committing.
