import mysql.connector
import bcrypt

def ensure_db():
    conn = mysql.connector.connect(host='localhost', user='root', password='Dipa#123')
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS mydata")
    cursor.execute("USE mydata")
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
    # Create simple users table for web UI authentication
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS users (
            username VARCHAR(50) PRIMARY KEY,
            password VARCHAR(255),
            role VARCHAR(20)
        )"""
    )

    # Seed an admin user if not exists (username: admin, password: admin123)
    cursor.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
    if cursor.fetchone()[0] == 0:
        pw = 'admin123'.encode('utf-8')
        hashed = bcrypt.hashpw(pw, bcrypt.gensalt())
        cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", ('admin', hashed.decode('utf-8'), 'admin'))
    conn.commit()
    cursor.close()
    conn.close()
    print("Database 'mydata' and table 'student' ensured.")

if __name__ == '__main__':
    ensure_db()
