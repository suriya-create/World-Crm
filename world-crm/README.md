# World CRM

A full-stack **CRM platform** built with **Django** and **MySQL**, inspired by Zoho CRM's
product/pricing flow and enterprise admin console. Includes user authentication, a
pricing calculator, order & billing management, and a full-featured Admit
Records console (search, filters, sorting, pagination, CRUD, CSV/Excel/PDF export,
and activity logging).

## Tech Stack

- **Backend:** Python, Django 6
- **Database:** MySQL (via PyMySQL)
- **Auth/Security:** Custom Django user model, bcrypt password hashing, session-based auth
- **Frontend:** HTML5, CSS3, JavaScript, Chart.js (dashboard charts), SheetJS & jsPDF (client-side export)
- **Testing:** Pytest

## Live Modules

| Module | What it does |
|---|---|
| Marketing site | Home, Pricing, Compare Editions, Request a Demo |
| Pricing Calculator | Dynamic plan/add-on price calculation, saved as `PriceEstimate` |
| Auth | Sign up / sign in / logout with hashed passwords & sessions |
| Billing & Checkout | Billing info capture, order creation, stubbed payment gateway, non-sensitive payment record storage |
| Admit Console | Enterprise dashboard — stat cards, revenue/status charts, global search, CRUD on records/requests, CSV/Excel/PDF export, full activity audit log |

## Folder structure

```
zoho_crm/                  # Django project (settings, root urls)
    settings.py
    urls.py
manage.py

pages/                     # Django app — one view per page
    views.py               # TemplateView for each page
    urls.py                # named routes (home, signin, signup, ...)
    templates/pages/        # all HTML templates live here
        home.html            (was home.html)
        signin.html
        signup.html
        calculator.html
        compare.html
        request.html
        order_summary.html   (was order-summary.html)
        dashboard.html        (was index.html — the CRM app screen)
    static/pages/
        style.css
        script.js
```

## URL map

| URL               | Name          | Page                                   |
|--------------------|---------------|-----------------------------------------|
| `/`                 | `home`        | Marketing home page (was `home.html`)   |
| `/signin/`          | `signin`      | Sign in                                 |
| `/signup/`          | `signup`      | Sign up                                 |
| `/pricing/`         | `pricing`     | Pricing page                            |
| `/calculator/`      | `calculator`  | License / price calculator              |
| `/compare/`         | `compare`     | Compare editions                        |
| `/request-demo/`    | `request`     | Request a demo                          |
| `/order-summary/`   | `order_summary` | Order summary / checkout              |
| `/dashboard/`       | `dashboard`   | CRM dashboard (was `index.html`)        |

## What was fixed

- Every page moved into `pages/templates/pages/` and referenced through
  Django's `{% url %}` tag instead of hard-coded `.html` filenames, so links
  keep working no matter what the routes are called.
- `style.css` and `script.js` (only used by the dashboard) moved to
  `pages/static/pages/` and loaded with `{% load static %}` /
  `{% static %}`, Django's standard static-file convention.
- Fixed cross-page links that pointed at the wrong target:
  - `signin.html` ⇄ `signup.html` now link to each other correctly.
  - The site logo / "Pricing" links in the calculator, compare, and
    order-summary pages now go to the real **home** and **calculator**
    pages instead of a non-existent `index.html`.
  - Footer links `zoho-crm-calculator.html` / `zoho-crm-compare.html` now
    point at the actual calculator/compare pages.
  - "Get Started" / "See Pricing" buttons on the home page now go to the
    local **signup**/**calculator** pages instead of the live zoho.com site
    (the App Store / Google Play buttons were left pointing externally,
    since those are real app downloads).
  - The "Payment Successful" button on the order summary page now sends
    the user to the **dashboard** (the actual CRM app) instead of a
    dead link.
- The dashboard's old `index.html` was renamed `dashboard.html` since
  "index" was ambiguous with the marketing home page — this avoids two
  different pages both claiming to be "index".

## Run it

```bash
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open http://127.0.0.1:8000/

## Authentication, Billing & Payments (new)

**Setup**
```
pip install -r requirements.txt      # installs Django, mysqlclient, bcrypt
```
Create a MySQL database and set env vars (or edit zoho_crm/settings.py directly):
```
DB_NAME=zoho_crm_db  DB_USER=root  DB_PASSWORD=...  DB_HOST=127.0.0.1  DB_PORT=3306
```
Then:
```
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```

**What's implemented**
- Custom `User` model (table `users`): full_name, email, phone_number, password (bcrypt-hashed via `PASSWORD_HASHERS`).
- `/signup/` and `/signin/` — real POST handling, Django sessions via `login()`, errors/success shown with `django.contrib.messages`.
- `/logout/` — ends the session.
- `/order-summary/` and `/checkout/` — require login (redirect to `/signin/?next=...` otherwise).
  - `/checkout/` (POST, JSON) saves billing info (`billing_information` table, linked to the user), creates an `orders` row, sends payment details to `pages/payment_gateway.py` (a stub — swap in real Stripe/PayPal calls), then stores only non-sensitive results in `payments` (payment_id, transaction_id, status, method, last 4 digits, date). Raw card numbers/CVVs are never written to the database.
- All queries go through the Django ORM (parameterized automatically — no raw SQL, no injection risk).
- Foreign keys: `billing_information.user_id → users.id`, `orders.user_id → users.id`, `payments.order_id → orders.id`.

---

## What's new in this update (admit.html console)

- **New models**: `AdmitRecord` (table `admit_records`), `ActivityLog` (table `activity_logs`), `Setting` (table `settings`)
- **New page**: `/admit/` → `pages/templates/pages/admit.html` — a full enterprise dashboard with:
  - Top navbar: logo, global search (live, cross-module), notifications, messages, calendar shortcut, dark/light toggle, settings, profile dropdown
  - Sidebar: Dashboard, Admit Records, Orders, Requests, Calculator History, Users, Reports, Calendar, Analytics, Settings, Logout
  - Dashboard: stat cards, Chart.js revenue + status charts, recent activity feed
  - Every module (Admit Records, Orders, Requests, Calculator History) has server-side search, status filter, column sorting, and pagination
  - Full CRUD (create/edit/delete) on **Admit Records** and **Requests** via modal forms with validation
  - Export to **CSV** (server-generated), **Excel** and **PDF** (generated client-side via SheetJS/jsPDF, no extra Python deps)
  - All create/update/delete/login/logout actions are written to `activity_logs`

### Run it against your local MySQL (root/root)

```bash
# 1. Create the database
mysql -u root -proot -e "CREATE DATABASE IF NOT EXISTS zoho_crm_db CHARACTER SET utf8mb4;"

# 2. Install deps
pip install -r requirements.txt

# 3. Apply migrations (creates all tables incl. the 3 new ones)
python manage.py migrate

# 4. Create an admin/staff account to access /admit/ and /admin-panel/
python manage.py createsuperuser

# 5. Run
python manage.py runserver
```

Then visit:
- `http://127.0.0.1:8000/signin/` — sign in
- `http://127.0.0.1:8000/admit/` — new Admit Console (staff/superuser only)
- `http://127.0.0.1:8000/admin-panel/` — original lightweight admin dashboard (still available)

`DB_USER`/`DB_PASSWORD`/`DB_HOST` can be overridden via environment variables; they default to `root` / `root` / `127.0.0.1` already in `settings.py`.

## Project Structure

```
world-crm/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── zoho_crm/              # Django project config (settings, root urls, wsgi/asgi)
├── pages/                 # Main app — views, models, templates, static files
│   ├── models.py          # User, BillingInformation, Order, Payment, DemoRequest,
│   │                       PriceEstimate, AdmitRecord, ActivityLog, Setting
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   ├── payment_gateway.py # Stub — swap in real Stripe/PayPal integration
│   ├── templates/pages/   # All HTML templates
│   ├── static/pages/      # CSS, JS
│   ├── images/            # Static images used in templates
│   └── migrations/
└── tests/                 # Pytest test suite
```

## Deployment (Vercel)

Vercel is serverless, so Django needs a small adapter layer — already included:
`api/index.py` (WSGI entry point), `vercel.json` (routing/build config), and
`build_files.sh` (installs deps, collects static files, runs migrations).

1. Push this repo to GitHub, import it on [vercel.com](https://vercel.com).
2. Vercel needs a **Postgres database it can reach at build time** — create one on
   [Neon](https://neon.tech) or [Supabase](https://supabase.com) (both have free
   tiers), and copy its connection string.
3. On the Vercel project → **Settings → Environment Variables**, add (for
   Production *and* Preview):
   - `DATABASE_URL` = the Postgres connection string
   - `SECRET_KEY` = any long random string
   - `DEBUG` = `False`
   - `VERCEL` = `1` (lets settings.py auto-allow `*.vercel.app`)
4. Redeploy. Vercel runs `build_files.sh` (installs deps, `collectstatic`,
   `migrate`) then serves the app through `api/index.py`.
5. Visit the deployment URL shown on the project's Deployments tab.

**Note:** Vercel's free tier runs your app as short-lived serverless functions —
fine for a portfolio demo, but sessions/state don't persist between cold starts
the way they would on a normal server. For a more traditional always-on
deployment, see the Render section below instead.

## Deployment (Render)

The app is production-ready for [Render](https://render.com) with Postgres:

1. Push this repo to GitHub.
2. On Render: **New → Web Service** → connect the repo.
   - Build Command: `./build.sh`
   - Start Command: `gunicorn zoho_crm.wsgi:application`
3. **New → PostgreSQL** → create a free database, copy its **Internal Database URL**.
4. On the web service → **Environment**, add:
   - `DATABASE_URL` = the Postgres URL from step 3
   - `SECRET_KEY` = any long random string
   - `DEBUG` = `False`
   - `ALLOWED_HOSTS` = `your-app-name.onrender.com`
5. Deploy. Render runs `build.sh` (installs deps, collects static, migrates) automatically on every push.

Locally, the project still uses MySQL by default (no `DATABASE_URL` set) — see the "Run it" section above.

## License

This project is for educational/portfolio purposes. Not affiliated with or
endorsed by Zoho Corporation.
