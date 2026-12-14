# Infrastructure & Deployment Configuration

Local development services (Postgres and Redis) live in the root `docker-compose.yml`.
Production deployment templates and configuration live in this directory.

## Production environment checklist

Use `infra/.env.production.example` as the template for your host's environment variables or secret manager.

When `APP_ENV=production`, the API validates security-critical settings at startup and refuses to boot if any check fails:

1. **`JWT_SECRET`** — Must be a cryptographically random string of at least 32 characters and must not start with `change-me`. Generate one with:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
2. **`CORS_ORIGINS`** — Must list one or more explicit `https://` origins (comma-separated, no `*` wildcard, no `http://`, and no `localhost` / loopback hosts). Example:
   ```env
   CORS_ORIGINS=https://app.vestiq.lk
   ```
3. **`API_INTERNAL_URL`** — Set when building the web app. The web server forwards `/api/v1` to this address, so browsers need only the web address. Set `NEXT_PUBLIC_API_URL` instead only if browsers should call the API directly.
4. **`PUBLIC_WEB_URL`** — The public HTTPS address printed inside passport QR codes.
5. **Demo data** — Do not run `python -m app.seed` in production. It creates a login with a known password.
