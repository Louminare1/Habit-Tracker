from datetime import datetime, date
from database.habit_db import db_manager

class HabitService:
    
    @staticmethod
    def calculate_streak(habit_id):
        logs = db_manager.get_logs_for_habit(habit_id)
        if not logs:
            return 0
        
        # Sort by date ascending for streak calculation
        logs.sort(key=lambda x: x[2])  # Sort by date column
        
        streak = 0
        today = date.today()
        current_date = today
        
        # Check backwards from today
        for i in range(len(logs)):
            log_date = datetime.strptime(logs[-(i+1)][2], '%Y-%m-%d').date()
            if log_date == current_date and logs[-(i+1)][3] == 1:  # status = 1 (done)
                streak += 1
                current_date = date.fromordinal(current_date.toordinal() - 1)
            else:
                break
        
        return streak

    @staticmethod
    def calculate_completion_rate(habit_id, days=30):
        logs = db_manager.get_logs_for_habit(habit_id, limit=days)
        if not logs:
            return 0.0
        
        completed = sum(1 for log in logs if log[3] == 1)  # status = 1
        total = len(logs)
        
        return (completed / total * 100) if total > 0 else 0.0

    @staticmethod
    def get_today_status(habit_id):
        today = date.today().isoformat()
        status = db_manager.get_habit_status_for_date(habit_id, today)
        return status == 1 if status is not None else False

    @staticmethod
    def toggle_today_status(habit_id):
        today = date.today().isoformat()
        current_status = db_manager.get_habit_status_for_date(habit_id, today)
        new_status = 0 if current_status == 1 else 1
        
        return db_manager.log_habit_for_date(habit_id, today, new_status)

    @staticmethod
    def validate_habit_name(name):
        return bool(name and name.strip())

    @staticmethod
    def get_habit_summary(habit_id):
        habit = db_manager.get_habit_by_id(habit_id)
        if not habit:
            return {}
        
        streak = HabitService.calculate_streak(habit_id)
        completion_rate = HabitService.calculate_completion_rate(habit_id)
        today_done = HabitService.get_today_status(habit_id)
        
        return {
            'habit': habit,
            'streak': streak,
            'completion_rate': completion_rate,
            'today_done': today_done,
            'total_logs': len(db_manager.get_logs_for_habit(habit_id))
        }