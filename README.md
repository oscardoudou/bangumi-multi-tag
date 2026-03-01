# Architecture Overview

This project is a **data pipeline + web application** for multi-tag search on Bangumi (`bgm.tv`), deployed at `cityhunter.me`.

- Data ingestion starts from Scrapy crawlers.
- A Django API serves search and user-collection features.
- PostgreSQL stores domain data.
- Redis supports cache, timeline diffing, and Celery broker queues.
- Celery workers run background sync/refresh jobs.
- React frontend consumes backend APIs (implemented in a separate frontend project).

## System design at first glance

This first diagram is intentionally **runtime-focused** (not repo-focused): traffic entry, core app services, storage, async processing, and external dependencies.

<!-- Insert exported draw.io image here -->

![First-glance system architecture](docs/diagram.png)

> Notes:
> - Framing as **Message Queue** is fully acceptable; this is a system-design abstraction. The implementation here is Redis as broker.
> - Having API/cron tasks as producers is also normal; a dedicated producer service is optional, not required.
> - `bgm.tv` is shown in an **External systems** boundary to clearly indicate third-party ownership.

## 1) Monitor/update tasks (timeline incremental update)

The monitor flow tracks recent timeline events and computes **incremental subject IDs** using Redis event keys.

```mermaid
sequenceDiagram
  participant T as Scheduler (Celery/task trigger)
  participant MS as Monitor Spider
  participant MP as Monitor Pipeline
  participant R as Redis
  participant DB as PostgreSQL

  T->>MS: Crawl bgm timeline page
  MS-->>MP: Emit TimelineSnapshot(events grouped by user/action/minute/platform)
  MP->>R: Check previous 5-minute derived event keys
  alt matching key exists
    MP->>R: Read cached subject list
    MP->>MP: Compute added = crawled - remained
    MP->>R: Update cached event list
    MP->>DB: Update only added subjects
  else no matching key
    MP->>R: Write current subject list as base event key
    MP->>DB: Process current crawled subjects
  end
```

## 2) OAuth + private collection sync

Private mode enables user-level collection/tag search by linking Bangumi OAuth and syncing user collections.

```mermaid
sequenceDiagram
  participant User
  participant DJ as Django OAuth API
  participant BGM as bgm.tv OAuth
  participant DB as PostgreSQL
  participant Beat as Celery Beat
  participant CW as Celery Worker

  User->>DJ: OAuth authorize callback(code)
  DJ->>BGM: Exchange code for access_token/refresh_token
  BGM-->>DJ: token payload + expiry
  DJ->>DB: upsert UserOauthToken

  Beat->>CW: Daily check expiring tokens
  CW->>DB: Query tokens expiring within advance window
  CW->>CW: Schedule staggered refresh jobs
  CW->>BGM: Refresh token (refresh_token grant)
  BGM-->>CW: New access token / expiry
  CW->>DB: Persist updated tokens

  User->>DJ: Trigger sync user collections
  DJ->>CW: Queue sync tasks by subject type/status
  CW->>BGM: Crawl user collection pages with valid token
  CW->>DB: Store/update user collection records
```

## 3) CD pipeline and runtime deployment

```mermaid
sequenceDiagram
  participant Dev as Developer
  participant GH as GitHub Actions (master push)
  participant DH as Docker Hub
  participant S as cityhunter.me Server
  participant DC as docker compose stack

  Dev->>GH: Push to master
  GH->>DH: Build + push backend:latest
  GH->>S: SSH deployment script
  S->>DH: Pull latest backend image
  S->>S: Run migrate in temporary container
  S->>DC: Restart bgm-backend + bgm-celery-worker
  S->>DC: Restart bgm-nginx (refresh upstream resolution)
```
