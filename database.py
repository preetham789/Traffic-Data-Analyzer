import os
from tkinter import messagebox


class DatabaseManager:
    """Small MySQL helper for account storage and project database setup."""

    def __init__(self):
        self.host = os.getenv("MYSQL_HOST", "localhost")
        self.user = os.getenv("MYSQL_USER", "root")
        self.password = os.getenv("MYSQL_PASSWORD", "")
        self.database = os.getenv("MYSQL_DATABASE", "traffic_data_analyzer")
        self.port = int(os.getenv("MYSQL_PORT", "3306"))
        self.connection = None

    def connect(self):
        try:
            import mysql.connector

            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                port=self.port,
            )
            self._create_database()
            self.connection.database = self.database
            self._create_tables()
            return True
        except ModuleNotFoundError:
            messagebox.showerror(
                "Missing Dependency",
                "mysql-connector-python is not installed for this Python interpreter.\n\n"
                "Run:\npython -m pip install mysql-connector-python",
            )
            return False
        except Exception as exc:
            messagebox.showerror(
                "Database Error",
                "Could not connect to MySQL.\n\n"
                "Check that MySQL is running and update MYSQL_USER / MYSQL_PASSWORD "
                "environment variables if needed.\n\n"
                f"Details: {exc}",
            )
            return False

    def _create_database(self):
        cursor = self.connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
        cursor.close()

    def _create_tables(self):
        cursor = self.connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                email VARCHAR(120) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS dataset_uploads (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL,
                file_name VARCHAR(255) NOT NULL,
                row_count INT NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.connection.commit()
        cursor.close()

    def register_user(self, full_name, username, password, email):
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                """
                INSERT INTO users (full_name, username, password, email)
                VALUES (%s, %s, %s, %s)
                """,
                (full_name, username, password, email),
            )
            self.connection.commit()
            cursor.close()
            return True, "Registration successful."
        except Exception as exc:
            if getattr(exc, "errno", None) == 1062:
                return False, "Username already exists."
            return False, f"Registration failed: {exc}"

    def login_user(self, username, password):
        cursor = self.connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, full_name, username FROM users WHERE username=%s AND password=%s",
            (username, password),
        )
        user = cursor.fetchone()
        cursor.close()
        return user

    def save_dataset_upload(self, username, file_name, row_count):
        cursor = self.connection.cursor()
        cursor.execute(
            """
            INSERT INTO dataset_uploads (username, file_name, row_count)
            VALUES (%s, %s, %s)
            """,
            (username, file_name, row_count),
        )
        self.connection.commit()
        cursor.close()

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
