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
