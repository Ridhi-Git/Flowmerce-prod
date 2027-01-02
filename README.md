# Flowmerce

One application to track and manage an e-commerce business with two Shopify stores: SEO & Blog, Shipping, Ads, Creative, CRO and Instagram on one Python backend, one Next.js frontend and one Supabase (PostgreSQL) database.

This is a public copy. Internal documents, the changelog, server deploy files and some database files are left out, and order numbers, tracking numbers, ad codes and store addresses in the code and tests are made up. Comments may point to `docs/` files that are not included here.

## Layout

| Folder | What it holds |
|---|---|
| `Flowmerce/src/flowmerce/` | Python backend (FastAPI); one folder per module under `modules/` |
| `Flowmerce/frontend/` | Next.js and React web interface (JavaScript/JSX only) |
| `Flowmerce/tests/` | Backend tests (pytest); frontend tests are in `Flowmerce/frontend/tests/` |
| `Flowmerce/db/central/`, `new-database-sql/` | Database SQL |
| `Flowmerce/scripts/` | Launcher and maintenance scripts |

## Set up and run (Windows PowerShell, from `Flowmerce/`)

Needs Python 3.14 and Node.js.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev,seo]"
copy .env.example .env
python scripts\run_flowmerce.py
```

`.env.example` lists every setting by name. Set `RIDHI_SHOPIFY_SHOP` and `CPC_SHOPIFY_SHOP` to the real store addresses, and `AMAZON_MCF_SHEET_ID` if the Amazon tracking sheet is used: this copy holds no real defaults. Never commit `.env`.

## Checks (from `Flowmerce/`)

```powershell
pytest
ruff check .
mypy
cd frontend; node --test "tests/*.test.mjs"; npm run build
```
