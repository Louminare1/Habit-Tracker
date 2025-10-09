# Habit Tracker

## Project Title
Habit Tracker - Personal Daily Habit Management System

## Proponent(s)
Angelou A. Nangcas - BSCS

## Project Overview
The Habit Tracker is a desktop application designed to help users create, manage, and track their daily habits effectively. This application allows users to establish consistent routines by providing an intuitive interface to log habit completion, view progress, and maintain accountability. Developed using Python with PyQt6 for the graphical interface and SQLite for data persistence, the application offers a clean and user-friendly experience for personal habit management.

## Features
● Add, edit, and delete habit records
● Daily habit logging and tracking
● Store and retrieve habit data in SQLite database
● Display habit completion status and history
● Modern desktop interface with Fusion style
● Form and table layout for easy data entry and viewing
● Simple validation for data integrity
● Habit frequency management (daily, weekly, etc.)

## Screenshots

![Habit Tracker Application](habit-tracker-screenshot.png)

The main interface shows:
- **Left Panel**: Add/Edit Habit form with fields for name, description, frequency, and daily status
- **Right Panel**: Habits List table displaying all created habits with their details
- **Clean Design**: Modern PyQt6 interface with intuitive layout and color-coded action buttons


## Code Design and Structure

### Project Structure
```
habit-tracker/
├── src/
│   ├── database/
│   │   └── habit_db.py    # Database operations and SQLite management
│   ├── models/
│   │   └── habit_service.py  # Business logic layer
│   └── ui/
│       └── habit_ui.py    # PyQt6 desktop interface
├── data/
│   └── habits.db          # SQLite database file
├── main.py                # Main program entry point
├── requirements.txt       # Project dependencies
└── README.md             # Project documentation
```

### Database Schema
**Habits Table:**
- habit_id (Primary Key)
- name (Habit name)
- description (Habit description)
- created_date (Creation timestamp)
- frequency (Daily, weekly, etc.)
- active (Status flag)

**Logs Table:**
- log_id (Primary Key)
- habit_id (Foreign Key)
- date (Log date)
- status (Completion status)
- note (Optional notes)

### Architecture
The application follows a layered architecture pattern:

- **Database Layer** (`habit_db.py`): Handles all SQLite operations via the `db_manager` class
- **UI Layer** (`habit_ui.py`): PyQt6 desktop interface managing user interactions and display
- **Models Layer** (`habit_service.py`): Business logic and data processing (extensible for future features)
- **Main Entry** (`main.py`): Application startup and initialization

### Key Components
- **`main.py`**: Application entry point that initializes the GUI
- **`src/ui/habit_ui.py`**: Main window implementation with form and table layout
- **`src/database/habit_db.py`**: Database manager with CRUD operations like `add_habit()`, `get_all_habits()`, `deactivate_habit()`
- **`src/models/habit_service.py`**: Service layer for business logic (prepared for future enhancements)

## Installation and Usage

### Requirements
- Python 3.11+
- PyQt6
- SQLite (included with Python)

### Setup Instructions
1. Clone or download the project
2. Navigate to the project directory
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python main.py
   ```
