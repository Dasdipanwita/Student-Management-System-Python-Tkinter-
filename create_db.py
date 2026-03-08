import mysql.connector
import sqlite3
import bcrypt

def ensure_db():
    try:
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
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS users (
                username VARCHAR(50) PRIMARY KEY,
                password VARCHAR(255),
                role VARCHAR(20)
            )"""
        )
        cursor.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
        if cursor.fetchone()[0] == 0:
            pw = 'admin123'.encode('utf-8')
            hashed = bcrypt.hashpw(pw, bcrypt.gensalt())
            cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", ('admin', hashed.decode('utf-8'), 'admin'))
        conn.commit()
        cursor.close()
        conn.close()
        print("Database 'mydata' and table 'student' ensured (MySQL).")
    except Exception as e:
        print("MySQL unavailable, switching to SQLite.")
        conn = sqlite3.connect('students.db')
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
            pw = 'admin123'.encode('utf-8')
            hashed = bcrypt.hashpw(pw, bcrypt.gensalt())
            cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ('admin', hashed.decode('utf-8'), 'admin'))
        conn.commit()
        cursor.close()
        conn.close()
        print("Database 'students.db' and table 'student' ensured (SQLite).")

if __name__ == '__main__':
    ensure_db()
