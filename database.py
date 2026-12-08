
import mysql.connector
from mysql.connector import Error


DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "your_mysql_password",
    "database": "product_warranty_db",
}


class DatabaseManager:
    def __init__(self, config=None):
        if config is None:
            self.config = DB_CONFIG
        else:
            self.config = config

    def get_connection(self):
        return mysql.connector.connect(**self.config)

    def test_connection(self):
        connection = None
        try:
            connection = self.get_connection()
            return connection.is_connected()
        except Error as err:
            print(f"Database connection error: {err}")
            return False
        finally:
            if connection is not None and connection.is_connected():
                connection.close()

    def fetch_all(self, query, params=()):
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, params)
            return cursor.fetchall()
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None and connection.is_connected():
                connection.close()

    def fetch_one(self, query, params=()):
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, params)
            return cursor.fetchone()
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None and connection.is_connected():
                connection.close()

    def insert(self, query, params=()):
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute(query, params)
            connection.commit()
            return cursor.lastrowid
        except Error as err:
            if connection is not None and connection.is_connected():
                connection.rollback()
            raise err
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None and connection.is_connected():
                connection.close()

    def execute(self, query, params=()):
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute(query, params)
            connection.commit()
            return cursor.rowcount
        except Error as err:
            if connection is not None and connection.is_connected():
                connection.rollback()
            raise err
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None and connection.is_connected():
                connection.close()
