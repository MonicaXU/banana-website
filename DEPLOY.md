# Deploy Banana Bliss publicly

## Important

This app currently stores comments in a local SQLite file:

- `banana_bliss.db`

That works great locally, but on many cloud hosts, local disk can be temporary.

## Public deployment option: Render

1. Upload this folder to GitHub.
2. Create a new **Web Service** on Render.
3. Connect your GitHub repo.
4. Use these settings:
   - **Runtime:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python server.py`
5. Deploy.

## Environment variables

Optional:

- `PORT` — provided automatically by most hosts
- `HOST=0.0.0.0`
- `DATABASE_PATH=/var/data/banana_bliss.db` if your host supports persistent disk

## Persistence warning

If you deploy with plain SQLite and no persistent disk, customer comments may be lost after restarts or redeploys.

For long-term public use, use one of these:

- persistent disk + SQLite
- PostgreSQL
- Supabase

## Health check

The app exposes:

- `/healthz`

## Local run

```bash
python3 server.py
```
