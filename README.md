Student Management System — Web UI

This repository started as a Tkinter desktop app. A minimal Flask web UI has been added for multi-user access.

Quick start

1. Install dependencies

```bash
python -m pip install -r requirements.txt
```

2. Ensure MySQL server is running and credentials in `create_db.py`/`app.py` match your setup.

3. Create DB/table (run once):

```bash
python create_db.py
```

4. Run the web app:

```bash
python app.py
```

Open http://localhost:5000 in a browser.

Notes

- The web UI exposes a simple REST API at `/api/students` for CRUD operations.
- The Flask app calls `ensure_db()` on startup to create the `mydata` database and `student` table if missing.
- For production use, run behind a WSGI server (gunicorn) and secure DB credentials with environment variables.

Render deployment

This project can be deployed on Render as a Python web service.

1. Push this repository to GitHub.

2. In Render, create a new Blueprint or Web Service from the repository.

3. If you use the included `render.yaml`, Render will:
	- install dependencies from `requirements.txt`
	- start the app with Gunicorn on Render's assigned port
	- mount a persistent disk at `/var/data`
	- store the SQLite database at `/var/data/students.db`

4. Set these environment variables in Render:

```text
ADMIN_PASSWORD=choose-a-strong-admin-password
JWT_SECRET=choose-a-long-random-secret
```

5. Deploy the service, then open the Render URL.

Important deployment notes

- If no MySQL server is configured through `DB_HOST`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME`, the app falls back to SQLite.
- On Render, SQLite should point to the mounted disk path using `SQLITE_PATH=/var/data/students.db` so data survives redeploys.
- The default admin account is created only if no admin user exists yet.
