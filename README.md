# Habit Tracker

A simple habit tracking desktop application with PyQt5 GUI.

## Project Structure

```
habit-tracker/
├── src/
│   ├── database/          # Database operations
│   ├── models/            # Business logic
│   └── ui/               # Desktop interface
├── data/                  # Database files
├── main.py               # Main program
└── requirements.txt      # Dependencies
```

## Features

- Create and manage habits
- Daily habit logging  
- Streak tracking
- Completion statistics
- Modern desktop interface

## Requirements

- Python 3.11+
- PyQt5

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

- **Database Layer**: SQLite operations
- **Models Layer**: Calculations and business logic  
- **UI Layer**: Desktop GUI interface