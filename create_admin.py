import pymysql
from werkzeug.security import generate_password_hash
from db import get_db_connection

def init_admin():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect to database.")
        return
        
    try:
        with conn.cursor() as cursor:
            # Ensure table exists
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
            
            username = 'admin'
            password = generate_password_hash('admin123')
            
            # Check if admin already exists
            cursor.execute("SELECT id FROM admins WHERE username = %s", (username,))
            if cursor.fetchone():
                print("Default admin user already exists.")
            else:
                cursor.execute("INSERT INTO admins (username, password) VALUES (%s, %s)", (username, password))
                conn.commit()
                print("Default admin created successfully.")
    except pymysql.MySQLError as err:
        print(f"Error: {err}")
    finally:
        conn.close()

if __name__ == '__main__':
    init_admin()
