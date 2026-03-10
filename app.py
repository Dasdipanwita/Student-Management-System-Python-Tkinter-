from flask import Flask, render_template, request, jsonify, send_file, Response, send_from_directory
from create_db import ensure_db
import sqlite3
import mysql.connector
import uuid
from functools import wraps
import os
import jwt
import datetime
import bcrypt
import io
import csv

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global flag for DB type
USE_SQLITE = False

# Ensure database/table exist
try:
    ensure_db()
    logger.info("Database initialized successfully.")
except Exception as e:
    logger.error(f"Error during database initialization: {e}")

app = Flask(__name__, template_folder='templates', static_folder='static')

SQLITE_PATH = os.environ.get('SQLITE_PATH', 'students.db')

DB_CONFIG = dict(
    host=os.environ.get('DB_HOST', 'localhost'),
    user=os.environ.get('DB_USER', 'root'),
    password=os.environ.get('DB_PASSWORD', 'Dipa#123'),
    database=os.environ.get('DB_NAME', 'mydata'),
    connection_timeout=5
)
JWT_SECRET = os.environ.get('JWT_SECRET', 'change-me-please')
JWT_ALGO = 'HS256'


def get_sqlite_conn():
    """Connect to configured SQLite path, or fall back to local db file."""
    try:
        parent = os.path.dirname(SQLITE_PATH)
        if parent:
            os.makedirs(parent, exist_ok=True)
        return sqlite3.connect(SQLITE_PATH)
    except Exception as e:
        logger.warning(f"SQLite path '{SQLITE_PATH}' unavailable ({e}); falling back to local students.db")
        return sqlite3.connect('students.db')


def get_conn():
    global USE_SQLITE
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        USE_SQLITE = False
        return conn
    except Exception:
        USE_SQLITE = True
        return get_sqlite_conn()


def execute_query(cur, query, params=None):
    if USE_SQLITE:
        query = query.replace('%s', '?')
    if params:
        cur.execute(query, params)
    else:
        cur.execute(query)
    return cur


def require_token(role=None):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            auth = request.headers.get('Authorization', '')
            if not auth.startswith('Bearer '):
                return jsonify({'error': 'Authorization required'}), 401
            token = auth.split(' ', 1)[1].strip()
            try:
                payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
            except Exception:
                return jsonify({'error': 'Invalid or expired token'}), 401
            if role and payload.get('role') != role:
                return jsonify({'error': 'Insufficient permissions'}), 403
            request.user = payload
            return f(*args, **kwargs)
        return wrapped
    return decorator


@app.route('/api/login', methods=['POST'])
def login():
    payload = request.json or {}
    username = payload.get('username')
    password = payload.get('password')
    if not username or not password:
        return jsonify({'error': 'username and password required'}), 400
    try:
        conn = get_conn()
        cur = conn.cursor()
        execute_query(cur, 'SELECT password, role FROM users WHERE username=%s', (username,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        if not row:
            return jsonify({'error': 'invalid credentials'}), 401
        stored_password, role = row
        # stored_password may be plaintext (older) or bcrypt hash
        if stored_password.startswith('$2'):
            ok = bcrypt.checkpw(password.encode('utf-8'), stored_password.encode('utf-8'))
        else:
            ok = (password == stored_password)
            # upgrade stored plaintext to bcrypt
            if ok:
                try:
                    conn2 = get_conn(); cur2 = conn2.cursor();
                    newhash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                    execute_query(cur2, 'UPDATE users SET password=%s WHERE username=%s', (newhash, username))
                    conn2.commit(); cur2.close(); conn2.close()
                except Exception:
                    pass
        if not ok:
            return jsonify({'error': 'invalid credentials'}), 401
        payload = {
            'username': username,
            'role': role,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=8)
        }
        token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)
        return jsonify({'token': token, 'role': role, 'username': username})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/register-admin', methods=['POST'])
def register_admin():
    payload = request.json or {}
    username = payload.get('username')
    password = payload.get('password')
    if not username or not password:
        return jsonify({'error': 'username and password required'}), 400
    try:
        conn = get_conn(); cur = conn.cursor()
        # If any admin exists, don't allow creating another admin
        execute_query(cur, "SELECT COUNT(*) FROM users WHERE role='admin'")
        if cur.fetchone()[0] > 0:
            cur.close(); conn.close()
            return jsonify({'error': 'admin already exists'}), 400
        # Ensure username is unique
        execute_query(cur, "SELECT COUNT(*) FROM users WHERE username=%s", (username,))
        if cur.fetchone()[0] > 0:
            cur.close(); conn.close()
            return jsonify({'error': 'username already exists'}), 409
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        execute_query(cur, 'INSERT INTO users (username, password, role) VALUES (%s, %s, %s)', (username, hashed, 'admin'))
        conn.commit(); cur.close(); conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/')
def root():
    # If no admin exists, prompt to create one; otherwise show login page
    try:
        conn = get_conn()
        cur = conn.cursor()
        execute_query(cur, "SELECT COUNT(*) FROM users WHERE role='admin'")
        cnt = cur.fetchone()[0]
        cur.close()
        conn.close()
        logger.info(f"Root access: {cnt} admin(s) found. USE_SQLITE={USE_SQLITE}")
        if cnt == 0:
            return render_template('register_admin.html')
        else:
            return render_template('login.html')
    except Exception as e:
        logger.error(f"Error in root: {e}")
        return render_template('login.html')


@app.route('/app')
def index():
    return render_template('index.html')






@app.route('/api/export/csv', methods=['GET'])
@require_token(role='admin')
def export_csv():
    try:
        conn = get_conn()
        cur = conn.cursor()
        execute_query(cur, "SELECT * FROM student")
        rows = cur.fetchall()
        cur.close()
        conn.close()

        si = io.StringIO()
        cw = csv.writer(si)
        header = ["Dep", "Course", "Year", "Semester", "StudentID", "Name", "Division", "Roll", "Gender", "Dob", "Email", "Phone", "Address", "Teacher"]
        cw.writerow(header)
        for r in rows:
            cw.writerow(r)
        output = si.getvalue().encode('utf-8')
        return Response(output, mimetype='text/csv', headers={"Content-disposition": "attachment; filename=students.csv"})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/export/pdf', methods=['GET'])
@require_token(role='admin')
def export_pdf():
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
        from reportlab.lib import colors
    except Exception:
        return jsonify({'error': 'reportlab not installed'}), 500

    try:
        conn = get_conn()
        cur = conn.cursor()
        execute_query(cur, "SELECT * FROM student")
        rows = cur.fetchall()
        cur.close()
        conn.close()

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        data = [["Dep", "Course", "Year", "Semester", "StudentID", "Name", "Division", "Roll", "Gender", "Dob", "Email", "Phone", "Address", "Teacher"]]
        for r in rows:
            data.append([str(x) for x in r])
        table = Table(data)
        style = TableStyle([('GRID', (0,0), (-1,-1), 0.25, colors.black), ('BACKGROUND',(0,0),(-1,0),colors.lightgrey)])
        table.setStyle(style)
        doc.build([table])
        buffer.seek(0)
        return send_file(buffer, as_attachment=True, download_name='students.pdf', mimetype='application/pdf')
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/students', methods=['POST'])
@require_token(role='admin')
def add_student():
    payload = request.json or {}
    required = ["Dep", "Course", "Year", "Semester", "StudentID", "Name", "Division", "Email"]
    for k in required:
        if not payload.get(k):
            return jsonify({"error": f"{k} is required"}), 400
    try:
        conn = get_conn()
        cur = conn.cursor()
        # Check for existing StudentID to avoid UNIQUE constraint errors
        execute_query(cur, "SELECT COUNT(*) FROM student WHERE StudentID=%s", (payload.get('StudentID'),))
        if cur.fetchone()[0] > 0:
            cur.close(); conn.close()
            return jsonify({"error": "StudentID already exists"}), 409

        execute_query(cur,
            "INSERT INTO student VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                payload.get('Dep', ''),
                payload.get('Course', ''),
                payload.get('Year', ''),
                payload.get('Semester', ''),
                payload.get('StudentID', ''),
                payload.get('Name', ''),
                payload.get('Division', ''),
                payload.get('Roll', ''),
                payload.get('Gender', ''),
                payload.get('Dob', ''),
                payload.get('Email', ''),
                payload.get('Phone', ''),
                payload.get('Address', ''),
                payload.get('Teacher', '')
            )
        )
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"status": "ok"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/students/<student_id>', methods=['PUT'])
@require_token(role='admin')
def update_student(student_id):
    payload = request.json or {}
    try:
        conn = get_conn()
        cur = conn.cursor()
        execute_query(cur, 
            "UPDATE student SET Dep=%s, Course=%s, Year=%s, Semester=%s, Name=%s, Division=%s, Roll=%s, Gender=%s, Dob=%s, Email=%s, Phone=%s, Address=%s, Teacher=%s WHERE StudentID=%s",
            (
                payload.get('Dep', ''),
                payload.get('Course', ''),
                payload.get('Year', ''),
                payload.get('Semester', ''),
                payload.get('Name', ''),
                payload.get('Division', ''),
                payload.get('Roll', ''),
                payload.get('Gender', ''),
                payload.get('Dob', ''),
                payload.get('Email', ''),
                payload.get('Phone', ''),
                payload.get('Address', ''),
                payload.get('Teacher', ''),
                student_id
            )
        )
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"status": "ok"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/students/<student_id>', methods=['DELETE'])
@require_token(role='admin')
def delete_student(student_id):
    try:
        conn = get_conn()
        cur = conn.cursor()
        execute_query(cur, "DELETE FROM student WHERE StudentID=%s", (student_id,))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"status": "ok"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/users', methods=['GET'])
@require_token(role='admin')
def list_users():
    try:
        conn = get_conn()
        cur = conn.cursor()
        execute_query(cur, 'SELECT username, role FROM users')
        rows = cur.fetchall()
        cur.close()
        conn.close()
        data = [{'username': r[0], 'role': r[1]} for r in rows]
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/students', methods=['GET'])
@require_token(role='admin')
def list_students():
    conn = get_conn()
    cur = conn.cursor()
    execute_query(cur, "SELECT * FROM student")
    rows = cur.fetchall()
    cols = ["Dep", "Course", "Year", "Semester", "StudentID", "Name", "Division", "Roll", "Gender", "Dob", "Email", "Phone", "Address", "Teacher"]
    data = [dict(zip(cols, row)) for row in rows]
    cur.close()
    conn.close()
    return jsonify(data)


# Serve images from the college_images folder so templates can reference them
@app.route('/college_images/<path:filename>')
def college_images(filename):
    return send_from_directory('college_images', filename)


@app.route('/api/users/<username>/password', methods=['PUT'])
@require_token()
def change_password(username):
    """Change password for a user.
    - Admins can change any user's password without the current password.
    - Regular users can change only their own password and must provide `current_password`.
    Request JSON: { "current_password": "...", "new_password": "..." }
    """
    payload = request.json or {}
    new_password = payload.get('new_password')
    current_password = payload.get('current_password')
    if not new_password:
        return jsonify({'error': 'new_password required'}), 400

    requester = getattr(request, 'user', {})
    requester_username = requester.get('username')
    requester_role = requester.get('role')

    # Authorization: admin can change any; users only themselves
    if requester_username != username and requester_role != 'admin':
        return jsonify({'error': 'insufficient permissions'}), 403

    try:
        conn = get_conn(); cur = conn.cursor()
        execute_query(cur, 'SELECT password FROM users WHERE username=%s', (username,))
        row = cur.fetchone()
        if not row:
            cur.close(); conn.close()
            return jsonify({'error': 'user not found'}), 404
        stored_password = row[0]

        # If requester is not admin changing someone else, verify current_password
        if requester_role != 'admin' or requester_username == username:
            # User changing own password must provide current_password
            if not current_password:
                cur.close(); conn.close()
                return jsonify({'error': 'current_password required'}), 400
            if stored_password.startswith('$2'):
                ok = bcrypt.checkpw(current_password.encode('utf-8'), stored_password.encode('utf-8'))
            else:
                ok = (current_password == stored_password)
            if not ok:
                cur.close(); conn.close()
                return jsonify({'error': 'current password is incorrect'}), 401

        # Set new bcrypt-hashed password
        newhash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        execute_query(cur, 'UPDATE users SET password=%s WHERE username=%s', (newhash, username))
        conn.commit(); cur.close(); conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/users/<username>', methods=['DELETE'])
@require_token(role='admin')
def delete_user(username):
    try:
        conn = get_conn()
        cur = conn.cursor()
        execute_query(cur, 'DELETE FROM users WHERE username=%s', (username,))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500



if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug, use_reloader=False)
