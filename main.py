"""
Habit Tracker - Main Entry Point

Simple habit tracking application with console and desktop interfaces.
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def main():
    """Main entry point for the Habit Tracker application"""
    print("Starting Habit Tracker...")
    
    try:
        from ui.desktop_app import main as desktop_main
        desktop_main()
    except ImportError:
        print("Error: PyQt5 not installed. Run: pip install PyQt5")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()