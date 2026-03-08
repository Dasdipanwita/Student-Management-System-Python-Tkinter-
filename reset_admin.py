import sqlite3
import bcrypt

DB_PATH = 'students.db'
USERNAME = 'admin'
PASSWORD = 'admin123'

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
# Ensure users table exists (SQLite schema)
c.execute("""CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT,
    role TEXT
)""")
# Hash password and insert or replace
pw = PASSWORD.encode('utf-8')
hashed = bcrypt.hashpw(pw, bcrypt.gensalt()).decode('utf-8')
c.execute("INSERT OR REPLACE INTO users (username, password, role) VALUES (?,?,?)", (USERNAME, hashed, 'admin'))
conn.commit()
conn.close()
print(f"Admin user '{USERNAME}' set to password: {PASSWORD}")
