import mysql.connector
import sys

try:
    conn = mysql.connector.connect(host='127.0.0.1', user='root', password='Dipa#123', port=3306, connection_timeout=5)
    print('OK: Connected to MySQL at 127.0.0.1:3306')
    conn.close()
except Exception as e:
    print('ERROR:', repr(e))
    sys.exit(1)
