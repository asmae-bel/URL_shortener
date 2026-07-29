# Django URL Shortener

## Setup
```bash
pip install django
python manage.py migrate
python manage.py runserver
```
Then open http://127.0.0.1:8000/

## Endpoints
- `GET  /`                → simple frontend (form + recent links table)
- `POST /api/shorten`     → body `{"url": "https://..."}` (JSON) or form field `url`
                             returns `{"original_url", "short_code", "short_url"}`
- `GET  /<short_code>`    → 302 redirect to the original URL (also increments a hit counter)

## Notes
- Storage: SQLite (Django's default `db.sqlite3`), via the `URLMapping` model in `shortener/models.py`.
- Short codes are 6-character random alphanumeric strings, checked for uniqueness before saving.
- Submitting the same long URL twice returns the same short code instead of creating a duplicate.
- Admin panel: create a superuser (`python manage.py createsuperuser`) then visit `/admin/` to view/manage links.

## Example (curl)
```bash
curl -X POST http://127.0.0.1:8000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/some/long/path"}'
```
