# Let’s Encrypt: cityhunter.me incident, resolution, and runbook

This document summarizes a troubleshooting arc for an expired certificate on `cityhunter.me` (SGP), why manual DNS issuance blocked `certbot renew`, the preferred fix (standalone HTTP-01), verification steps, execution, and optional future improvements.

---

## 1. Discovery of the issue

| Observation | Detail |
|-------------|--------|
| **Symptom** | TLS certificate expired; clients saw certificate errors on `https://cityhunter.me`. |
| **Expiry (example)** | `notAfter=Mar 22 03:57:18 2026 GMT` — past that date, browsers and `curl` report expiry. |
| **`certbot renew --dry-run`** | Failed for **cityhunter.me** (and also **anidb.me** when run without scoping) with: `PluginError('An authentication script must be provided with --manual-auth-hook when using the manual plugin non-interactively.')`. |

**Root cause (technical):** The lineage was created with `certbot certonly --manual --preferred-challenges dns`. Renewal files under `/etc/letsencrypt/renewal/` stored `authenticator = manual`. Non-interactive renewal (cron/systemd timer or `renew --dry-run`) cannot complete manual DNS challenges without `--manual-auth-hook` / `--manual-cleanup-hook`.

**Operational note:** `certbot renew` processes **all** renewal configs unless scoped. Only cityhunter was in scope for the fix; use `--cert-name cityhunter.me` to avoid unrelated lineages (e.g. anidb.me) affecting dry-runs.

---

## 2. Recalling related context (“why it was set up that way”)

Earlier work followed a **“repoint with certificate pre-setup”** pattern:

1. Point the domain at an old origin (e.g. SFO) while preparing the new server (SGP).
2. Issue a certificate on SGP using **DNS-01** (`--manual` + TXT records at `_acme-challenge.*`) so validation does not depend on HTTP reaching SGP **before** DNS cutover.
3. Configure nginx (or Docker-mounted certs) on SGP.
4. Switch DNS to SGP so TLS is already valid at flip time (minimal downtime).

That workflow **explains** manual DNS-01; it does **not** make automatic renewal possible without extra automation.

---

## 3. Options discussed (initial)

| Approach | Pros | Cons |
|----------|------|------|
| **Repeat manual `certonly --manual --dns`** | Same as original issuance; no new tools. | Not auto-renewable non-interactively; TXT records each time; error-prone long term. |
| **`certbot renew` as-is** | One command idea. | Fails for manual lineages without hooks. |
| **DNS API plugin (e.g. DigitalOcean)** | True auto-renew for DNS-01; good for pre-cutover / wildcards. | Requires API token with DNS write; feels “heavy” if you rarely use API keys. |
| **HTTP-01: `standalone`** | No DNS API; `renew` works non-interactively once renewal config uses standalone. | Must bind **host port 80** during validation; nothing else may take 80 at that instant; domain must resolve to this host. |
| **HTTP-01: `webroot`** | Nginx keeps running; no stopping service. | Need `/.well-known/acme-challenge/` served on port 80; compose must publish 80 if nginx serves it in container. |

---

## 4. Thought process and preferred direction

- **Goal:** Auto-renew in a familiar way — ideally `sudo certbot renew --dry-run` (or timer-driven renew) **without** introducing a DNS provider API token, matching past experience with “simple” setups.
- **Trade-off accepted:** DNS-01 manual was chosen for **zero-downtime migration**; moving to **HTTP-01 standalone** trades that migration convenience for **simpler ongoing renewal**, assuming port 80 is reachable from the internet at renew time.
- **Deleted old TXT records:** Irrelevant for the next issuance; each validation uses **new** challenge values. They only matter during an active manual run.

---

## 5. Clarifications asked and answers (short)

| Question | Clarification |
|----------|----------------|
| Why does `standalone` sometimes need stopping nginx? | Certbot binds the host port (usually **80**). If nginx (or anything) already listens on 80, certbot cannot bind. With **only 443** published and nothing on host 80, there may be **no** stop needed. |
| `domain:80` vs `ip:80` for Let’s Encrypt | Validation uses the **domain** in the certificate; LE fetches `http://<domain>/.well-known/...`. IP-only tests are a rough connectivity check, not a substitute. |
| Is one `certonly` command “enough”? | Yes: it **issues** (or re-issues) the cert and updates `/etc/letsencrypt/live/<name>/` symlinks; archive gets numbered `cert1`, `cert2`, … under `archive/` — **normal**, not broken. |
| Does messy `archive/` break `renew`? | **No.** `live/` symlinks point at the latest; `renew` uses the renewal config and authenticator. |
| UFW / DO firewall | Inactive UFW and no DO Cloud Firewall on the droplet means no extra block from those layers; “connection refused” on 80 usually means **no listener**, not necessarily firewall denial. |

---

## 6. How we ensured the fix could work

1. **DNS:** `cityhunter.me` / `www.cityhunter.me` resolve to the SGP droplet.
2. **Port 80:** Host not listening on 80 before certbot; firewall story allowed opening 80 when certbot bound it.
3. **Preflight (optional):** `sudo python3 -m http.server 80` then `curl http://cityhunter.me/` from outside to prove public 80 reaches the host.
4. **Dry-run (optional before real issue):** `sudo certbot certonly --standalone ... --dry-run`.

---

## 7. Actual execution (summary)

**Issuance / migration to standalone:**

```bash
sudo certbot certonly --standalone \
  -d cityhunter.me \
  -d www.cityhunter.me \
  --cert-name cityhunter.me
```

**Observed outcome (example):** New certificate through same lineage; expiry extended (e.g. to ~2026-06-22); Certbot reports scheduled renewal task.

**Docker / nginx layout:** Certs are **not** read directly from Let’s Encrypt paths inside the container. After each issuance or renew, sync files into the bind-mounted paths and reload nginx, for example:

```bash
sudo cp /etc/letsencrypt/live/cityhunter.me/fullchain.pem /home/yz/docker/nginx/cert.pem
sudo cp /etc/letsencrypt/live/cityhunter.me/privkey.pem  /home/yz/docker/nginx/key.pem
# adjust ownership if needed, then:
cd /path/to/compose && docker compose restart bgm-nginx
```

**Verify:**

```bash
openssl s_client -connect cityhunter.me:443 -servername cityhunter.me </dev/null 2>/dev/null | openssl x509 -noout -dates
curl -vI https://cityhunter.me
```

---

## 8. SOP / runbook (future reference)

### 8.1 When the cert is near expiry or expired

1. Confirm DNS A/AAAA for `cityhunter.me` and `www.cityhunter.me` → SGP (and fix/remove bad AAAA if IPv6 breaks validation).
2. Ensure **host port 80** is free during the run (`sudo ss -ltnp 'sport = :80'`).
3. Renew or re-issue:

   ```bash
   sudo certbot certonly --standalone \
     -d cityhunter.me \
     -d www.cityhunter.me \
     --cert-name cityhunter.me
   ```

   Or rely on timer:

   ```bash
   sudo certbot renew --cert-name cityhunter.me
   ```

4. **Always** copy PEMs to Docker paths and **restart/reload** nginx (see §7).
5. Confirm TLS dates and site load.

### 8.2 Routine validation (no issuance)

```bash
sudo certbot renew --cert-name cityhunter.me --dry-run
```

If this fails, typical causes: port 80 in use, firewall change, wrong DNS, or renewal config still pointing at `manual` without hooks.

### 8.3 Automate post-renew (recommended)

Certbot updates `/etc/letsencrypt/live/...` only. Add a **`--deploy-hook`** (or a script referenced in renewal params) that:

1. Copies `fullchain.pem` and `privkey.pem` to `/home/yz/docker/nginx/cert.pem` and `key.pem`.
2. Restarts the nginx container or reloads nginx inside it.

Example pattern (adjust paths and service names):

```bash
sudo certbot renew --cert-name cityhunter.me \
  --deploy-hook '/path/to/sync-certs-and-reload-nginx.sh'
```

Or edit `/etc/letsencrypt/renewal/cityhunter.me.conf` to set `renew_hook` once you have a vetted script.

### 8.4 Lineage vs one-off domains

- Use `--cert-name cityhunter.me` whenever you only want this certificate.
- Keep unrelated manual lineages (e.g. other domains) separate; they still need hooks or a one-time migration to standalone/webroot/DNS plugin.

---

## 9. Further improvement: DNS plugin and API

Use when you need **any** of:

- **Wildcard** `*.example.com` (requires DNS-01).
- **Issuance before DNS points** at this server (same “pre-setup” pattern as original).
- **No exposure** of port 80, or unreliable HTTP reachability.

**DigitalOcean example (high level):**

1. Install `python3-certbot-dns-digitalocean` (or distribution equivalent).
2. Store API token in a root-only credentials file (`chmod 600`).
3. `certbot certonly --dns-digitalocean --dns-digitalocean-credentials /path/to/creds.ini -d cityhunter.me -d www.cityhunter.me --cert-name cityhunter.me`

Trade-off: operational overhead of a **scoped** API token vs fully automated DNS-01 without manual TXT.

---

## 10. Quick reference: file locations (typical)

| Path | Role |
|------|------|
| `/etc/letsencrypt/live/cityhunter.me/` | Symlinks to current cert + key (use these for copy or app config). |
| `/etc/letsencrypt/archive/cityhunter.me/` | Historical `certN.pem`, `fullchainN.pem`, … |
| `/etc/letsencrypt/renewal/cityhunter.me.conf` | Authenticator and renewal parameters (`standalone` vs `manual`). |
| `/home/yz/docker/nginx/cert.pem`, `key.pem` | Paths mounted into nginx container per project layout. |

---

*Document generated from a support thread: expired manual-DNS lineage, migration to standalone HTTP-01, Docker cert sync, and optional DNS-plugin path.*
