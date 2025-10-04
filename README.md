# Habit Tracker

A simple habit tracking desktop application with PyQt6 GUI.

## Project Structure

```
habit-tracker/
├── src/
│   ├── database/
│   │   └── habit_db.py    # Database operations (renamed from __init__.py)
│   ├── models/
│   │   └── habit_service.py  # Business logic (optional - not used in pure CRUD mode)
│   └── ui/
│       └── habit_ui.py    # Desktop interface (renamed from desktop_app.py)
├── data/
│   └── habits.db          # SQLite database
├── main.py                # Main program entry point
└── requirements.txt       # Dependencies
```

## Features

- Create and manage habits (CRUD operations)
- Daily habit logging  
- Simple validation
- Modern desktop interface with Fusion style
- Form + Table layout (1:3 ratio)

## Requirements

- Python 3.12+
- PyQt6

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python main.py
   ```

## Database

Uses SQLite with two tables:

**Habits Table:**
- habit_id, name, description, created_date, frequency, active

**Logs Table:**  
- log_id, habit_id, date, status, note

## Architecture

**Pure CRUD Mode** (Current):
- **Database Layer** (`habit_db.py`): Direct SQLite operations via `db_manager`
- **UI Layer** (`habit_ui.py`): PyQt6 desktop interface with direct database calls
- **Models Layer** (`habit_service.py`): Not used in pure CRUD mode

The application follows a simple architecture with the UI directly calling database methods for all CRUD operations. No business logic or calculations are performed - just raw data display and manipulation.

## Key Files

- **`main.py`**: Application entry point, imports from `ui.habit_ui`
- **`src/ui/habit_ui.py`**: Main window with form and table layout
- **`src/database/habit_db.py`**: Database manager with methods like `add_habit()`, `get_all_habits()`, `deactivate_habit()`, etc.
- **`src/models/habit_service.py`**: Optional service layer (currently unused)