import sqlite3, bcrypt
conn = sqlite3.connect('students.db')
cur = conn.cursor()
cur.execute("SELECT username, password, role FROM users")
rows = cur.fetchall()
print('users:', rows)
for r in rows:
    username, pw, role = r
    print('username:', username, 'role:', role, 'stored:', pw)
    try:
        ok = bcrypt.checkpw('admin123'.encode('utf-8'), pw.encode('utf-8'))
    except Exception as e:
        ok = f'check error: {e}'
    print('bcrypt check admin123 ->', ok)
conn.close()
