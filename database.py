import sqlite3
import pandas as pd
from datetime import datetime
from config import settings

class Database:
    def __init__(self):
        self.conn = sqlite3.connect(settings.DATABASE_URL.replace("sqlite:///", ""), check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        self.conn.executescript('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE,
                password_hash TEXT,
                role TEXT,
                created_at TEXT
            );
            
            CREATE TABLE IF NOT EXISTS datasets (
                id INTEGER PRIMARY KEY,
                filename TEXT,
                row_count INTEGER,
                upload_date TEXT,
                user_id INTEGER,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
            
            CREATE TABLE IF NOT EXISTS customer_history (
                id INTEGER PRIMARY KEY,
                client_id INTEGER,
                segment TEXT,
                risque_churn REAL,
                ltv REAL,
                date TEXT
            );
        ''')
        self.conn.commit()
    
    def save_dataset(self, filename: str, df: pd.DataFrame, user_id: int = 1):
        df.to_sql('temp_data', self.conn, if_exists='replace', index=False)
        self.conn.execute("""
            INSERT INTO datasets (filename, row_count, upload_date, user_id)
            VALUES (?, ?, ?, ?)
        """, (filename, len(df), datetime.now().isoformat(), user_id))
        self.conn.commit()
    
    def get_connection(self):
        return self.conn

db = Database()