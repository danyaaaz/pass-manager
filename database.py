import sqlite3
import os

class DatabaseManager:
    def init(self, db_name=None):
        # На Render используем абсолютный путь
        if db_name is None:
            self.db_name = os.path.join(os.getcwd(), 'passwords.db')
        else:
            self.db_name = db_name
        self.init_database()  # Правильное название метода

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_database(self):  # Правильное название метода
        with self.get_connection() as conn:
            # Users table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Passwords table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS passwords (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    website TEXT NOT NULL,
                    username TEXT NOT NULL,
                    password TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            ''')
            
            conn.execute('CREATE INDEX IF NOT EXISTS idx_user_id ON passwords(user_id)')

    def user_exists(self, username):
        with self.get_connection() as conn:
            cursor = conn.execute('SELECT id FROM users WHERE username = ?', (username,))
            return cursor.fetchone() is not None

    def create_user(self, username, password_hash):
        try:
            with self.get_connection() as conn:
                conn.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', 
                           (username, password_hash))
            return True
        except sqlite3.IntegrityError:
            return False

    def authenticate_user(self, username, password_hash):
        with self.get_connection() as conn:
            cursor = conn.execute('SELECT id, username FROM users WHERE username = ? AND password_hash = ?', 
                                (username, password_hash))
            return cursor.fetchone()

    def add_password(self, user_id, website, username, password):
        with self.get_connection() as conn:
            conn.execute('''
                INSERT INTO passwords (user_id, website, username, password) 
                VALUES (?, ?, ?, ?)
            ''', (user_id, website, username, password))

    def get_user_passwords(self, user_id):
        with self.get_connection() as conn:
            cursor = conn.execute('''
                SELECT id, website, username, password, created_at 
                FROM passwords WHERE user_id = ? ORDER BY website
            ''', (user_id,))
            return cursor.fetchall()

    def delete_password(self, user_id, password_id):
        with self.get_connection() as conn:
            conn.execute('DELETE FROM passwords WHERE id = ? AND user_id = ?', 
                       (password_id, user_id))
