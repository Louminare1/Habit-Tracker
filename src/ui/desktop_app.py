import sys
from datetime import date
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QHBoxLayout, QPushButton, QListWidget, QListWidgetItem,
                            QDialog, QFormLayout, QLineEdit, QTextEdit, QComboBox,
                            QCheckBox, QLabel, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from database import db_manager
from models.habit_service import HabitService

class AddHabitDialog(QDialog):
    """Dialog for adding new habits"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Habit")
        self.setFixedSize(400, 250)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter habit name...")
        
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Optional description...")
        self.description_input.setMaximumHeight(80)
        
        self.frequency_combo = QComboBox()
        self.frequency_combo.addItems(["daily", "weekly", "monthly"])
        
        layout.addRow("Name:", self.name_input)
        layout.addRow("Description:", self.description_input)
        layout.addRow("Frequency:", self.frequency_combo)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.add_button = QPushButton("Add Habit")
        self.cancel_button = QPushButton("Cancel")
        
        self.add_button.clicked.connect(self.add_habit)
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.cancel_button)
        
        layout.addRow(button_layout)
        self.setLayout(layout)
    
    def add_habit(self):
        name = self.name_input.text().strip()
        description = self.description_input.toPlainText().strip()
        frequency = self.frequency_combo.currentText()
        
        if not HabitService.validate_habit_name(name):
            QMessageBox.warning(self, "Warning", "Habit name is required!")
            return
        
        if db_manager.add_habit(name, description, frequency):
            QMessageBox.information(self, "Success", "Habit added successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to add habit!")

class HabitItem(QWidget):
    """Custom widget for displaying habit items in the list"""
    
    def __init__(self, habit_data, parent=None):
        super().__init__(parent)
        self.habit_data = habit_data
        self.habit_id = habit_data[0]
        self.parent_window = parent
        self.setup_ui()
        self.update_status()
    
    def setup_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 5, 10, 5)
        
        # Habit info
        info_layout = QVBoxLayout()
        
        name_label = QLabel(self.habit_data[1])  # habit name
        name_label.setFont(QFont("Arial", 12, QFont.Bold))
        
        desc_label = QLabel(self.habit_data[2] if self.habit_data[2] else "No description")
        desc_label.setStyleSheet("color: gray;")
        
        freq_label = QLabel(f"Frequency: {self.habit_data[4]}")  # frequency
        freq_label.setStyleSheet("color: blue; font-size: 10px;")
        
        info_layout.addWidget(name_label)
        info_layout.addWidget(desc_label)
        info_layout.addWidget(freq_label)
        
        # Status checkbox
        self.status_checkbox = QCheckBox("Done today")
        self.status_checkbox.stateChanged.connect(self.toggle_status)
        
        # Stats display
        summary = HabitService.get_habit_summary(self.habit_id)
        streak = summary.get('streak', 0)
        rate = summary.get('completion_rate', 0)
        
        stats_layout = QVBoxLayout()
        self.streak_label = QLabel(f"🔥 {streak} days")
        self.streak_label.setStyleSheet("color: #FF6B35; font-weight: bold;")
        
        self.rate_label = QLabel(f"📊 {rate:.0f}%")
        self.rate_label.setStyleSheet("color: #4ECDC4; font-weight: bold;")
        
        stats_layout.addWidget(self.streak_label)
        stats_layout.addWidget(self.rate_label)
        
        # Delete button
        delete_button = QPushButton("Remove")
        delete_button.setStyleSheet("""
            QPushButton {
                background-color: #E74C3C;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #C0392B;
            }
        """)
        delete_button.clicked.connect(self.remove_habit)
        
        layout.addLayout(info_layout, 4)
        layout.addWidget(self.status_checkbox, 1)
        layout.addLayout(stats_layout, 1)
        layout.addWidget(delete_button, 1)
        
        self.setLayout(layout)
        
        # Add border
        self.setStyleSheet("""
            QWidget {
                border: 1px solid #BDC3C7;
                border-radius: 5px;
                margin: 2px;
                background-color: white;
            }
        """)
    
    def update_status(self):
        """Update checkbox based on today's status"""
        today_done = HabitService.get_today_status(self.habit_id)
        self.status_checkbox.setChecked(today_done)
    
    def toggle_status(self, state):
        """Handle checkbox toggle"""
        today = date.today().isoformat()
        status = 1 if state == Qt.Checked else 0
        
        if db_manager.log_habit_for_date(self.habit_id, today, status):
            # Update stats display
            summary = HabitService.get_habit_summary(self.habit_id)
            self.streak_label.setText(f"🔥 {summary.get('streak', 0)} days")
            self.rate_label.setText(f"📊 {summary.get('completion_rate', 0):.0f}%")
            
            if self.parent_window:
                status_msg = "completed" if status else "unchecked"
                self.parent_window.status_bar.showMessage(
                    f"Habit '{self.habit_data[1]}' {status_msg} for today!", 3000
                )
    
    def remove_habit(self):
        """Remove (deactivate) the habit"""
        reply = QMessageBox.question(
            self, "Confirm Remove", 
            f"Are you sure you want to remove '{self.habit_data[1]}'?\n\nThis action cannot be undone!",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if db_manager.deactivate_habit(self.habit_id):
                if self.parent_window:
                    self.parent_window.refresh_habits()
                    self.parent_window.status_bar.showMessage(
                        f"Habit '{self.habit_data[1]}' removed!", 3000
                    )

class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Habit Tracker")
        self.setGeometry(100, 100, 900, 600)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F8F9FA;
            }
        """)
        self.setup_ui()
        self.refresh_habits()
    
    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        title_label = QLabel("My Habits")
        title_label.setFont(QFont("Arial", 20, QFont.Bold))
        title_label.setStyleSheet("color: #2C3E50; margin: 10px;")
        
        # Button styling
        button_style = """
            QPushButton {
                background-color: #3498DB;
                color: white;
                border: none;
                padding: 12px 20px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 6px;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
        """
        
        add_habit_button = QPushButton("Add New Habit")
        add_habit_button.setStyleSheet(button_style.replace("#3498DB", "#27AE60").replace("#2980B9", "#229954"))
        add_habit_button.clicked.connect(self.show_add_habit_dialog)
        
        refresh_button = QPushButton("Refresh")
        refresh_button.setStyleSheet(button_style)
        refresh_button.clicked.connect(self.refresh_habits)
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(add_habit_button)
        header_layout.addWidget(refresh_button)
        
        # Stats bar
        self.stats_label = QLabel()
        self.stats_label.setStyleSheet("""
            QLabel {
                background-color: #ECF0F1;
                padding: 10px;
                border-radius: 5px;
                color: #34495E;
                font-weight: bold;
                margin: 5px;
            }
        """)
        
        # Habits list
        self.habits_list = QListWidget()
        self.habits_list.setStyleSheet("""
            QListWidget {
                background-color: transparent;
                border: none;
                outline: none;
            }
            QListWidget::item {
                background-color: transparent;
                margin: 3px;
                border: none;
                padding: 0px;
            }
        """)
        
        layout.addLayout(header_layout)
        layout.addWidget(self.stats_label)
        layout.addWidget(self.habits_list)
        
        central_widget.setLayout(layout)
        
        # Status bar
        self.status_bar = self.statusBar()
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background-color: #34495E;
                color: white;
                font-weight: bold;
            }
        """)
        self.status_bar.showMessage("Welcome to TRUTH Habit Tracker! 🎯")
    
    def update_stats_bar(self):
        """Update the statistics display"""
        habits = db_manager.get_all_habits(active_only=True)
        
        if not habits:
            self.stats_label.setText("📋 No habits yet. Click 'Add New Habit' to get started!")
            return
        
        total_habits = len(habits)
        completed_today = sum(1 for habit in habits if HabitService.get_today_status(habit[0]))
        progress_percent = (completed_today / total_habits * 100) if total_habits > 0 else 0
        
        self.stats_label.setText(
            f"📊 Today's Progress: {completed_today}/{total_habits} habits completed ({progress_percent:.0f}%) | "
            f"📈 Total Active Habits: {total_habits}"
        )
    
    def show_add_habit_dialog(self):
        """Show dialog to add new habit"""
        dialog = AddHabitDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_habits()
    
    def refresh_habits(self):
        """Refresh the habits list display"""
        self.habits_list.clear()
        habits = db_manager.get_all_habits(active_only=True)
        
        for habit in habits:
            item = QListWidgetItem()
            habit_widget = HabitItem(habit, self)
            
            item.setSizeHint(habit_widget.sizeHint())
            self.habits_list.addItem(item)
            self.habits_list.setItemWidget(item, habit_widget)
        
        self.update_stats_bar()

def main():
    """Main function to run the Desktop Habit Tracker application"""
    # Create Qt Application
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern look
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Start event loop
    return app.exec_()

if __name__ == "__main__":
    sys.exit(main())