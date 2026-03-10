import mysql.connector
import sqlite3
import bcrypt
import os


SQLITE_PATH = os.environ.get('SQLITE_PATH', 'students.db')


def connect_sqlite_with_fallback(path):
    """Connect to SQLite, creating parent dir when needed, with local fallback."""
    try:
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        return sqlite3.connect(path), path
    except Exception:
        fallback = 'students.db'
        return sqlite3.connect(fallback), fallback


def mysql_root_config():
    return {
        'host': os.environ.get('DB_HOST', 'localhost'),
        'user': os.environ.get('DB_USER', 'root'),
        'password': os.environ.get('DB_PASSWORD', 'Dipa#123'),
        'connection_timeout': 5
    }


def mysql_app_config():
    config = mysql_root_config()
    config['database'] = os.environ.get('DB_NAME', 'mydata')
    return config


def get_bootstrap_admin_password():
    return os.environ.get('ADMIN_PASSWORD', 'admin123').encode('utf-8')

def ensure_db():
    try:
        conn = mysql.connector.connect(**mysql_root_config())
        cursor = conn.cursor()
        database_name = mysql_app_config()['database']
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name}")
        cursor.execute(f"USE {database_name}")
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS student (
                Dep VARCHAR(50),
                Course VARCHAR(50),
                Year VARCHAR(50),
                Semester VARCHAR(50),
                StudentID VARCHAR(20) PRIMARY KEY,
                Name VARCHAR(100),
                Division VARCHAR(10),
                Roll VARCHAR(20),
                Gender VARCHAR(10),
                Dob VARCHAR(20),
                Email VARCHAR(100),
                Phone VARCHAR(20),
                Address VARCHAR(255),
                Teacher VARCHAR(100)
            )"""
        )
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS users (
                username VARCHAR(50) PRIMARY KEY,
                password VARCHAR(255),
                role VARCHAR(20)
            )"""
        )
        cursor.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
        if cursor.fetchone()[0] == 0:
            pw = get_bootstrap_admin_password()
            hashed = bcrypt.hashpw(pw, bcrypt.gensalt())
            cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", ('admin', hashed.decode('utf-8'), 'admin'))
        conn.commit()
        cursor.close()
        conn.close()
        print("Database 'mydata' and table 'student' ensured (MySQL).")
    except Exception as e:
        print("MySQL unavailable, switching to SQLite.")
        conn, active_path = connect_sqlite_with_fallback(SQLITE_PATH)
        cursor = conn.cursor()
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS student (
                Dep TEXT,
                Course TEXT,
                Year TEXT,
                Semester TEXT,
                StudentID TEXT PRIMARY KEY,
                Name TEXT,
                Division TEXT,
                Roll TEXT,
                Gender TEXT,
                Dob TEXT,
                Email TEXT,
                Phone TEXT,
                Address TEXT,
                Teacher TEXT
            )"""
        )
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password TEXT,
                role TEXT
            )"""
        )
        cursor.execute("SELECT COUNT(*) FROM users WHERE username=?", ('admin',))
        if cursor.fetchone()[0] == 0:
            pw = get_bootstrap_admin_password()
            hashed = bcrypt.hashpw(pw, bcrypt.gensalt())
            cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ('admin', hashed.decode('utf-8'), 'admin'))
        conn.commit()
        cursor.close()
        conn.close()
        print(f"Database '{active_path}' and table 'student' ensured (SQLite).")

if __name__ == '__main__':
    ensure_db()
