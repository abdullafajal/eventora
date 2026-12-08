# Eventora: Event Management & Registration Platform

Organizations sign up, create events, build a public landing page and a registration form
without code, limit seats by ticket category, and manage participants from a dashboard.
Every organization also gets its own site on a subdomain. All registrations are free.

![Eventora home page](docs/screenshots/home.png)

- **Live deployment:** not deployed; runs locally with Docker.

## Test account

| Organization email | Password |
|---|---|
| `demo@eventora.local` | `Demo-pass-2027` |

Created by the `seed_demo` command below. There is no platform admin account (admin panel not built).

## Screenshots

### Organizer dashboard
Registrations over time, ticket category share, seats filled, upcoming, past and recent activity.

![Dashboard with charts](docs/screenshots/dashboard.png)

### Drag-and-drop builder
Used for both organization sites and event landing pages.

![Drag-and-drop site builder](docs/screenshots/site-builder.png)

### Registration form builder

![Form builder](docs/screenshots/form-builder.png)

### Participants
Search, filters, full details and CSV export. (The people shown are generated sample data.)

![Participant list](docs/screenshots/participants.png)

### Public pages

| Organization site on its subdomain | Registration with live seat count |
|---|---|
| ![Organization site](docs/screenshots/organization-site.png) | ![Registration form](docs/screenshots/registration-form.png) |

| Home page features | Event page on a phone | Login |
|---|---|---|
| ![Feature list](docs/screenshots/features.png) | <img src="docs/screenshots/event-page-mobile.png" alt="Event page on mobile" width="220"> | ![Login page](docs/screenshots/login.png) |

### Ticket with QR code
Shown after registration, downloadable and attached to the confirmation email.

<img src="docs/screenshots/ticket.png" alt="Confirmation page with QR code ticket" width="420">

## Features

**Core modules (1–9)**

| Module | What is built |
|---|---|
| Organization accounts | Sign-up with logo and description, login, logout, access only to own data |
| Dashboard | Total and active events, registrations, upcoming and past events, recent registrations, quick create |
| Event creation | Three-step form: basics, date and venue, organizer and media (banner, logo) |
| Landing page builder | Drag-and-drop blocks, reorder, two header layouts, themes, colours, fonts, images, preview |
| Form builder | Nine field types, custom options, mandatory or optional, length and number rules |
| Tickets and capacity | Categories with quantities, event limit, registration window, live seats, automatic stop |
| Publishing | Readable public URL, publish, unpublish, close, reopen, cancel, delete |
| Registration | All answers saved, unique ID, confirmation page and email, downloadable ticket with QR code |
| Management | Per-event stats, participant search and filters, full details, CSV export |

**Bonus:** QR code ticket (download and email attachment), drag-and-drop builder, second layout, custom validation rules, charts, gallery and
video blocks, automated tests.

**Beyond the brief:** product home page, a site per organization on its own subdomain, ready-made
themes and undo in the builder, audit log, soft delete, Redis caching.

**Skipped:** platform admin panel, file-upload form fields.

## Tech stack and why

| Layer | Choice | Reason |
|---|---|---|
| API | Django 6 + Django REST Framework | Mature auth, ORM, migrations and validation |
| Database | PostgreSQL 17 | Relational integrity, row locks to prevent overbooking, JSON columns for page and form content |
| Jobs | Celery + Redis | Confirmation email is sent outside the request, with retries |
| Cache | Redis | Public pages, dashboard and stats, invalidated on every change |
| Frontend | Next.js (App Router), React, TypeScript, Tailwind CSS | Server-rendered public pages, typed UI |
| Tooling | Docker Compose, uv, ruff, mypy, pytest | Same setup on every machine |
| Errors | Sentry (optional) | Backend, worker and browser; no personal data sent |

## Run locally

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or Docker Engine with Compose v2), running.
- Git.
- Free ports: `3000` (app), `8000` (API), `8025` (email inbox).

Python, Node, PostgreSQL and Redis are **not** needed on your machine; they run in containers.

### Steps

1. **Clone the repository**

   ```bash
   git clone https://github.com/abdullafajal/eventora.git
   cd eventora
   ```

2. **Create the environment file**

   ```bash
   cp .env.example .env
   ```

   The defaults work for local use. To use your own secrets, edit `DJANGO_SECRET_KEY` and
   `POSTGRES_PASSWORD` in `.env` **before** the first start (`openssl rand -base64 48` makes one).

3. **Build and start**

   ```bash
   docker compose up -d --build
   ```

   The first run downloads images and packages, so it can take several minutes. Database
   migrations run automatically.

4. **Check that everything is up**

   ```bash
   docker compose ps
   ```

   You should see `db`, `redis`, `mailpit`, `backend`, `celery` and `frontend` running.

5. **Load demo data** (organization, published event, tickets and sample registrations)

   ```bash
   docker compose exec backend python manage.py seed_demo --with-registrations
   ```

6. **Open the app** and log in with `demo@eventora.local` / `Demo-pass-2027`.

| What | URL |
|---|---|
| App | http://localhost:3000 |
| Demo organization site | http://demo-tech-club.localhost:3000 |
| Demo event page | http://localhost:3000/event/techfest-2027 |
| API health | http://localhost:8000/api/v1/health/ |
| Sent emails (Mailpit) | http://localhost:8025 |

### Everyday commands

| Task | Command |
|---|---|
| Stop (data is kept) | `docker compose down` |
| Start again | `docker compose up -d` |
| Follow logs | `docker compose logs -f backend celery frontend` |
| Apply new migrations | `docker compose exec backend python manage.py migrate` |
| Restart the email worker after code changes | `docker compose restart celery` |
| Rebuild after dependency changes | `docker compose up -d --build -V` |
| **Delete all local data** | `docker compose down -v` |

### If something goes wrong

| Problem | Fix |
|---|---|
| `Cannot connect to the Docker daemon` | Start Docker Desktop and wait until it is ready. |
| `port is already allocated` | Stop whatever uses port 3000, 8000 or 8025, then start again. |
| Package download times out during build | Run `docker compose up -d --build` again; downloaded packages are cached. |
| Database password error after editing `.env` | The password is fixed when the database is first created. Run `docker compose down -v` (deletes data) and start again. |
| The first page load is slow | The development server compiles each page on first visit. |
| Confirmation email not arriving | Check Mailpit, then `docker compose logs celery`. Local email never leaves your machine. |

### Site name and domain

`SITE_NAME` (default `Eventora`) is the name shown in the UI and emails. The domain is set
separately: `NEXT_PUBLIC_ROOT_DOMAIN` locally (`localhost:3000`) and `PROD_ROOT_DOMAIN` for the
production compose file (for example `eventora.com`).

`PUBLIC_DOMAIN` is only the domain written in the home page text.

### Organization sites (subdomains)

Every organization gets `http://<name>.localhost:3000`, listing its published events
(demo: http://demo-tech-club.localhost:3000). Chrome, Firefox and Edge resolve `*.localhost`
without any setup. If a browser does not, use http://localhost:3000/org/<name> or add the
name to `/etc/hosts`.

On a real domain: set `NEXT_PUBLIC_ROOT_DOMAIN` (`PROD_ROOT_DOMAIN` for the production compose
file) to the domain, add a wildcard DNS record `*.domain`, a wildcard TLS certificate, and add
`.domain` to `DJANGO_ALLOWED_HOSTS`. Login and dashboard stay on the root domain.

### Production-style build

```bash
docker compose -f docker-compose.prod.yml up -d --build   # http://localhost:8080
```

Behind real HTTPS, set `DJANGO_SECURE_COOKIES=true`, `DJANGO_ALLOWED_HOSTS` (keep `backend`),
`PROD_FRONTEND_URL`, SMTP settings and the Sentry DSNs. The bundled nginx listens on plain
HTTP and sends its own scheme, so terminate TLS in that nginx or adjust `X-Forwarded-Proto`.

### Checks

```bash
docker compose exec backend sh -c "pytest && ruff check . && ruff format --check . && mypy ."
docker compose exec frontend sh -c "npm run lint && npm run typecheck"
```

## Project layout

```text
backend/
  config/settings/   base, local, test, production
  apps/core          soft delete, audit log, caching, errors, request logging
  apps/accounts      organizations, cookie-based JWT login
  apps/events        events, ticket categories, dashboard
  apps/pages         landing page builder
  apps/formbuilder   dynamic registration form and validation
  apps/registrations public registration, participants, CSV, email
  apps/sites         organization site design
frontend/src/        app/ (routes), components/, lib/ (API client, types)
deploy/              nginx config for the production build
design/prototypes/   static design explorations, not part of the app
docs/screenshots/    images used in this file
```

Each app keeps writes in `services.py`, reads in `selectors.py` and HTTP code in `api/`.

## API overview

Base path `/api/v1/`. Errors always look like `{"detail": "...", "errors": {...}}`.

| Area | Endpoints | Access |
|---|---|---|
| Auth | `auth/register/`, `auth/login/`, `auth/refresh/`, `auth/logout/`, `auth/me/` | Public, except `me` |
| Events | `events/`, `events/{id}/`, `events/{id}/publish/` and other state changes | Owner |
| Page builder | `events/{id}/page/`, `events/{id}/page/document/`, `site/` | Owner |
| Form and tickets | `events/{id}/fields/`, `events/{id}/tickets/` | Owner |
| Participants | `events/{id}/registrations/`, `.../export/`, `events/{id}/stats/` | Owner |
| Dashboard | `dashboard/`, `dashboard/analytics/?days=7\|30\|90` | Owner |
| Public | `public/events/{slug}/`, `.../register/`, `public/registrations/{code}/ticket/`, `public/organizations/{slug}/`, `public/registrations/{code}/` | Anyone |

## Database schema

```mermaid
erDiagram
    User ||--|| Organization : owns
    Organization ||--o{ Event : creates
    Event ||--|| LandingPage : has
    LandingPage ||--o{ PageSection : contains
    LandingPage ||--o{ PageImage : uploads
    Event ||--o{ FormField : asks
    Event ||--o{ TicketCategory : offers
    Event ||--o{ Registration : receives
    Organization ||--o| SiteDesign : styles
    SiteDesign ||--o{ SiteSection : contains
    Organization ||--o{ SiteImage : uploads
    TicketCategory ||--o{ Registration : "chosen in"
    User |o--o{ AuditLog : performs

    User { string email UK }
    Organization { string name
      string phone
      bool is_active }
    Event { string slug UK
      date date
      string status
      int capacity
      datetime registration_start
      datetime registration_end }
    LandingPage { string template
      json theme
      json highlights }
    PageSection { string section_type
      json content
      int position }
    FormField { string key
      string field_type
      bool required
      json options
      json rules }
    TicketCategory { string name
      int quantity }
    Registration { string code UK
      string full_name
      string email
      string phone
      json answers }
    AuditLog { string action
      string object_type
      string object_id
      json changes }
```

All domain tables carry `created_at`, `updated_at` and `deleted_at` (soft delete).
`AuditLog` is append-only.

## Design decisions

- **Tenant isolation:** every organizer query starts from the logged-in organization, so another
  organization's event returns 404.
- **No overbooking:** registration locks the event row (`SELECT ... FOR UPDATE`) before counting seats.
- **Answers are snapshots:** label, type and value are stored per registration, so editing the form
  does not corrupt old data.
- **Auth:** JWT in httpOnly cookies with CSRF protection; refresh tokens rotate and are blacklisted.
- **Same origin:** the browser only talks to the frontend origin, so no CORS is configured.
- **Safe input:** page JSON is validated per section type, links must be http(s), images must be
  uploads, and CSV cells are protected against formula injection.

## Assumptions

- One login per organization.
- The subdomain is generated from the organization name at sign-up and cannot be changed.
- Field labels are unique within an event (case-insensitive).
- Full name and email are always collected and required (needed for search and the email).
- One registration per email per event.
- Without a registration end date, registration stays open until the event day ends.
- Times are shown in Asia/Kolkata.
- An event needs at least one ticket category before it can be published.
- Public slugs are never reused, even after an event is deleted.

## Known issues

- No password reset or email verification.
- The ticket image uses a Latin font, so names in other scripts (for example Hindi) will not
  render correctly on it. There is no check-in scanner; the QR code opens the confirmation page.
- Organization profile can be edited through the API (`PATCH /api/v1/auth/me/`) but has no screen.
- The builder saves directly to the live page (no separate draft), and leaving it through an
  in-app link does not warn about unsaved changes.
- Dragging needs a mouse; on touch screens use the arrow and add buttons.
- Uploaded files are stored on local disk and are public to anyone who has the URL.
- A confirmation email is lost if Redis is unreachable at the moment of registration
  (the registration itself is saved and the error is logged).
- The production compose file has not been verified end to end.
- Safari was not tested with `*.localhost` subdomains.
