import pymysql
import os

def get_db_connection():
    """
    Establishes and returns a connection to the MySQL database.
    Update the host, user, password, and database name as needed.
    """
    try:
        connection = pymysql.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            user=os.environ.get('DB_USER', 'root'),
            password=os.environ.get('DB_PASSWORD', 'Rakshitha@2006'),
            database=os.environ.get('DB_NAME', 'placement_hub'),
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except pymysql.MySQLError as e:
        print(f"Error connecting to MySQL Database: {e}")
        return None
