import sqlite3
from datetime import date
from pathlib import Path

# Database file path
DB_PATH = Path(__file__).parent.parent.parent / "data" / "habits.db"

class DatabaseManager:
    def __init__(self):
        DB_PATH.parent.mkdir(exist_ok=True)
        self.conn = sqlite3.connect(str(DB_PATH))
        self.init_database()
    
    def init_database(self):
        # Create Habits table
        habits_stmt = """
            CREATE TABLE IF NOT EXISTS habits (
                habit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT DEFAULT '',
                created_date DATE NOT NULL,
                frequency TEXT DEFAULT 'daily',
                active BOOLEAN DEFAULT 1
            )
        """
        
        # Create Logs table
        logs_stmt = """
            CREATE TABLE IF NOT EXISTS logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                date DATE NOT NULL,
                status INTEGER DEFAULT 0,
                note TEXT DEFAULT '',
                FOREIGN KEY (habit_id) REFERENCES habits (habit_id),
                UNIQUE(habit_id, date)
            )
        """
        
        self.conn.execute(habits_stmt)
        self.conn.execute(logs_stmt)
        self.conn.commit()

    def add_habit(self, name, description="", frequency="daily"):
        try:
            if not name.strip():
                return False
            
            stmt = "INSERT INTO habits (name, description, created_date, frequency) VALUES (?, ?, ?, ?)"
            today = date.today().isoformat()
            self.conn.execute(stmt, (name.strip(), description.strip(), today, frequency))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def get_all_habits(self, active_only=True):
        if active_only:
            stmt = "SELECT * FROM habits WHERE active = 1 ORDER BY created_date DESC"
        else:
            stmt = "SELECT * FROM habits ORDER BY created_date DESC"
        
        return self.conn.execute(stmt).fetchall()

    def get_habit_by_id(self, habit_id):
        stmt = "SELECT * FROM habits WHERE habit_id = ? AND active = 1"
        row = self.conn.execute(stmt, (habit_id,)).fetchone()
        return row

    def log_habit_for_date(self, habit_id, target_date, status=1, note=""):
        try:
            stmt = "INSERT OR REPLACE INTO logs (habit_id, date, status, note) VALUES (?, ?, ?, ?)"
            self.conn.execute(stmt, (habit_id, target_date, status, note))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def get_logs_for_habit(self, habit_id, limit=None):
        if limit:
            stmt = "SELECT * FROM logs WHERE habit_id = ? ORDER BY date DESC LIMIT ?"
            return self.conn.execute(stmt, (habit_id, limit)).fetchall()
        else:
            stmt = "SELECT * FROM logs WHERE habit_id = ? ORDER BY date DESC"
            return self.conn.execute(stmt, (habit_id,)).fetchall()

    def get_habit_status_for_date(self, habit_id, target_date):
        stmt = "SELECT status FROM logs WHERE habit_id = ? AND date = ?"
        row = self.conn.execute(stmt, (habit_id, target_date)).fetchone()
        return row[0] if row else None

    def deactivate_habit(self, habit_id):
        try:
            stmt = "UPDATE habits SET active = 0 WHERE habit_id = ?"
            self.conn.execute(stmt, (habit_id,))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def close(self):
        if self.conn:
            self.conn.close()

db_manager = DatabaseManager()