import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name=None):
        if db_name is None:
            # На Render используем путь в домашней директории
            self.db_name = os.path.join(os.path.expanduser('~'), 'passwords.db')
        else:
            self.db_name = db_name
        self.init_database()
    
    # Остальной код остается таким же...