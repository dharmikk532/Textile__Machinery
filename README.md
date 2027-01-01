# Kim Textile Machinery

Industrial textile machinery sales and enquiry platform built with **Django 6.1**, **SQLite**, and responsive semantic HTML/CSS/JS.

## Project Structure

- `KimTextileMachinery/` — Project settings, root URL routing, WSGI/ASGI entrypoints
- `core/` — Home, About, Textile Machinery, Industrial Equipment, Services, Contact pages, shared context processor, custom error handlers (`403`, `404`, `500`), and demo seeding command
- `accounts/` — User registration, login/logout (POST-only), profile management, avatar uploads, password change
- `categories/` — Machinery categories (with `textile_machinery` and `industrial_equipment` divisions), listing and filtered detail views
- `machinery/` — Machinery product catalogue, search, multi-filter sidebar, pagination, gallery, PDF brochures
- `specifications/` — Reusable specification groups/definitions, machine specs, and side-by-side comparison matrix
- `enquiries/` — Customer enquiry & quotation requests with auto-generated reference codes (`ENQ-YYYYMMDD-XXXX`) and owner-restricted tracking
- `dashboard/` — Staff-only administration portal for managing machinery, categories, specifications, enquiries, and users
- `templates/` — Reusable base template, includes, error pages, and app templates
- `static/` — Responsive CSS design system (`css/main.css`) and progressive JS (`js/main.js`)
- `media/` — Upload root (`categories/`, `machinery/`, `brochures/`, `profiles/`)

## Quick Start

```powershell
# 1. Install dependencies (if not already installed)
python -m pip install -r requirements.txt

# 2. Apply database migrations
python manage.py migrate

# 3. Seed sample categories, machinery, specifications, and enquiries
python manage.py seed_demo

# 4. Run the test suite
python manage.py test

# 5. Start the development server
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Demo Credentials (created by `seed_demo`)

- **Administrator** (full `/dashboard/` & `/admin/` access): `admin` / `AdminPass123!`
- **Buyer Account** (customer enquiry tracking): `buyer` / `BuyerPass123!`

> Note: Change or remove demo credentials before deploying to any public environment.
