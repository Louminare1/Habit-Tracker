"""
Habit Tracker - Main Entry Point

Simple habit tracking application with console and desktop interfaces.
"""

import sys
import os

# Add src directory to Python path
src_path = os.path.join(os.path.dirname(__file__), "src")
sys.path.insert(0, src_path)

def main():
    """Main entry point for the Habit Tracker application"""
    print("Starting Habit Tracker...")
    
    try:
        from ui.habit_ui import main as desktop_main
        desktop_main()
    except ImportError:
        print("Error: PyQt6 not installed. Run: pip install PyQt6")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()