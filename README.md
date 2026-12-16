# Malabar Hardware Co. — Hardware & Sanitary Store

An online store and point-of-sale dashboard for a plumbing, sanitary and electrical hardware shop. Customers browse a catalogue, place orders with email OTP verification, and track them; staff run inventory, walk-in billing, offers and PDF sales reports from the same Django project.

Built as a final-year academic project. It is a working demo, not a production shop — see [This is a demo](#this-is-a-demo) before reading the code as an example of payments or auth.

![Storefront](docs/screenshots/home.png)

## What's in it

**Customer side**
- Catalogue with category, brand, search and price filters
- Cart, single-item "buy now", checkout with shipping details and email OTP
- Order history, order tracking, downloadable PDF invoice
- Product reviews, newsletter signup, a floating support chat with a keyword-driven auto-reply

**Staff side**
- Dashboard with revenue, order and stock metrics
- Product and stock management, flash offers, feedback inbox
- Order pipeline with status updates
- Walk-in (offline) customer billing with its own UPI QR receipt
- Sales, inventory, order and customer reports as PDFs
- Customer chat inbox

![Admin dashboard](docs/screenshots/admin-dashboard.png)

## Stack

| Layer | Choice |
| --- | --- |
| Backend | Django 5.2 (Python 3.10+) |
| Database | SQLite |
| Front end | Django templates, Bootstrap 5, vanilla CSS/JS |
| PDF | xhtml2pdf |
| Payments | Razorpay SDK installed; **not wired up** (see below) |

## Run it

```bash
pip install -r requirements.txt
python manage.py migrate && python manage.py seed_demo
python manage.py runserver
```

Then open http://127.0.0.1:8000/.

`seed_demo` loads 13 brands, 60 products, 3 demo customers and 8 orders. Every customer, order, address and phone number it creates is invented. It is safe to re-run: it clears the demo tables first.

Demo logins:

| Role | Username | Password |
| --- | --- | --- |
| Staff / admin panel | `admin` | `demo-admin-pass` |
| Customer | `demo_asha` | `demo-customer-pass` |

Set `DEMO_ADMIN_PASSWORD` before seeding to choose a different admin password, and change it before putting this anywhere public.

## Configuration

Settings read secrets from environment variables, optionally via a local `.env` file. Copy `.env.example` to `.env` and fill in what you need. `.env` is gitignored.

Nothing is required to run locally. With no email credentials configured, Django prints checkout OTP codes to the terminal instead of sending them, so the flow works end to end on a fresh clone.

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Signing key. A dev-only fallback is used if unset. |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP account for OTP mail. Use a Gmail app password, not your login password. |
| `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET` | Razorpay keys, if you wire the gateway up. |
| `UPI_ID` | Merchant VPA encoded into the payment QR codes. Defaults to a placeholder. |

## This is a demo

Being direct about what is real and what is not:

- **Online payment is fake.** There is no gateway call. `payment_done` marks a bill as `Paid` when the customer clicks "I have completed the payment". The Razorpay SDK and keys are present but no view calls them, and there is no signature verification. Do not use this flow to take money.
- **The OTP is not real verification.** It is a 4-digit `random` code held in the session, with no expiry and no attempt limit. It proves nothing and should be replaced with `secrets`, a 6-digit code, an expiry timestamp and a retry cap before it protects anything.
- **There is no product detail page.** Product cards go straight to checkout. Descriptions are stored in the database but not shown on any page.
- **The catalogue photos are placeholders** collected from public product listings, not licensed assets. Replace them before any real use.
- **Not hardened for production.** `DEBUG` is on, `ALLOWED_HOSTS` is `*`, static and media files are served by the development server, and `SECRET_KEY` falls back to a fixed development value.
- **No automated tests.** `shop/tests.py` is empty.

## Project layout

```
malabar_hardware/       project settings, URLs, WSGI/ASGI entry points
shop/
  models.py           Brand, Product, Customer, WalkinCustomer, Bill, BillItem,
                      CartItem, Feedback, NewsletterSubscriber, ChatMessage
  views.py            storefront, checkout, admin dashboard and report views
  demo_data.py        the invented catalogue used by seed_demo
  management/commands/seed_demo.py
  templates/shop/     all templates
  migrations/         24 migrations
media/images/         product photos referenced by the seed data
static/               CSS and site imagery
docs/screenshots/     screenshots used in this README
```

## Known rough edges

- Checkout writes the billing details from the session, so a returning customer retypes their address each order.
- Stock can go negative: the quantity is subtracted with no check against available stock.
- The embedded map on the home page points at the wrong business pin.
- Category values were inconsistent in the original data (`Plumbing` vs `plumbing`); the seed data normalises them.
- `shop/templates/shop/book_product.html` is an unused legacy template.
