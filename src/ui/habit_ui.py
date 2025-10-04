import sys
from datetime import date
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, QTextEdit, QComboBox, QCheckBox, QLabel, QMessageBox, QTableWidget, QTableWidgetItem
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from database.habit_db import db_manager


def build_habit_tracker():
    """Factory function to create the habit tracker main window"""
    return MainWindow()


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Habit Tracker")
        self.setGeometry(100, 100, 1000, 600)
        self.editing_id = None
        self._setup_ui()
        self._connect_signals()
        self.refresh()
    
    def _setup_ui(self):
        """Initialize UI components"""
        central = QWidget()
        self.setCentralWidget(central)
        main = QVBoxLayout()
        main.addWidget(self._create_header())
        content = QHBoxLayout()
        content.addLayout(self._create_form(), 1)
        content.addLayout(self._create_table(), 3)
        main.addLayout(content)
        central.setLayout(main)
        self.status_bar = self.statusBar()
        self.status_bar.setStyleSheet("QStatusBar{background:#34495E;color:white;font-weight:bold}")
        self.status_bar.showMessage("Welcome to Habit Tracker! ")
    
    def _create_header(self):
        """Create header section"""
        widget = QWidget()
        layout = QVBoxLayout()
        title = QLabel("Habit Tracker")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        title.setStyleSheet("color:#2C3E50;padding:15px")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        widget.setLayout(layout)
        widget.setStyleSheet("background:#ECF0F1;border-radius:5px")
        return widget
    
    def _create_form(self):
        """Create left form section"""
        form = QVBoxLayout()
        form.addWidget(QLabel("<b>Add/Edit Habit</b>"))
        form.addWidget(QLabel("Name:"))
        self.name = QLineEdit()
        self.name.setPlaceholderText("Enter habit name...")
        form.addWidget(self.name)
        form.addWidget(QLabel("Description:"))
        self.desc = QTextEdit()
        self.desc.setPlaceholderText("Optional description...")
        self.desc.setMaximumHeight(100)
        form.addWidget(self.desc)
        form.addWidget(QLabel("Frequency:"))
        self.freq = QComboBox()
        self.freq.addItems(["daily", "weekly", "monthly"])
        form.addWidget(self.freq)
        form.addWidget(QLabel("Today''s Status:"))
        self.check = QCheckBox("Completed today")
        form.addWidget(self.check)
        actions = QHBoxLayout()
        self.btn_save = QPushButton("Save")
        self.btn_save.setStyleSheet("QPushButton{background:#27AE60;color:white;padding:10px;border-radius:5px}QPushButton:hover{background:#229954}")
        self.btn_clear = QPushButton("Clear")
        self.btn_clear.setStyleSheet("QPushButton{background:#95A5A6;color:white;padding:10px;border-radius:5px}QPushButton:hover{background:#7F8C8D}")
        self.btn_del = QPushButton("Delete")
        self.btn_del.setStyleSheet("QPushButton{background:#E74C3C;color:white;padding:10px;border-radius:5px}QPushButton:hover{background:#C0392B}")
        actions.addWidget(self.btn_save)
        actions.addWidget(self.btn_clear)
        actions.addWidget(self.btn_del)
        form.addLayout(actions)
        form.addStretch()
        return form
    
    def _create_table(self):
        """Create right table section"""
        layout = QVBoxLayout()
        layout.addWidget(QLabel("<b>Habits List</b>"))
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Description", "Created", "Frequency"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)
        return layout
    
    def _connect_signals(self):
        """Connect widget signals to slots"""
        self.btn_save.clicked.connect(self.on_save)
        self.btn_clear.clicked.connect(self.on_clear)
        self.btn_del.clicked.connect(self.on_delete)
        self.table.cellDoubleClicked.connect(self.on_edit)
    
    def on_save(self):
        """Handle save button click"""
        try:
            name = self.name.text().strip()
            description = self.desc.toPlainText().strip()
            frequency = self.freq.currentText()
            
            # Simple validation - name is required
            if not name:
                self.status_bar.showMessage("❌ Habit name is required!", 3000)
                return
            
            if self.editing_id is None:
                # Create new habit
                if db_manager.add_habit(name, description, frequency):
                    if self.check.isChecked():
                        habits = db_manager.get_all_habits(active_only=True)
                        db_manager.log_habit_for_date(habits[0][0], date.today().isoformat(), 1)
                    self.status_bar.showMessage("✅ Habit added successfully!", 3000)
            else:
                # Update habit's today status
                today = date.today().isoformat()
                status = 1 if self.check.isChecked() else 0
                db_manager.log_habit_for_date(self.editing_id, today, status)
                self.status_bar.showMessage("✅ Habit updated!", 3000)
            
            self.on_clear()
            self.refresh()
        except Exception as e:
            self.status_bar.showMessage(f"❌ Error: {e}", 3000)
    
    def on_clear(self):
        """Clear the form"""
        self.editing_id = None
        self.name.clear()
        self.desc.clear()
        self.freq.setCurrentIndex(0)
        self.check.setChecked(False)
        self.btn_save.setText("Save")
    
    def on_delete(self):
        """Handle delete button click"""
        row = self.table.currentRow()
        if row < 0:
            self.status_bar.showMessage("⚠️ Please select a habit to delete!", 3000)
            return
        
        habit_id = int(self.table.item(row, 0).text())
        habit_name = self.table.item(row, 1).text()
        
        reply = QMessageBox.question(self, "Confirm Delete", 
            f"Are you sure you want to delete ''{habit_name}''?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            if db_manager.deactivate_habit(habit_id):
                self.status_bar.showMessage(f"✅ Habit ''{habit_name}'' deleted!", 3000)
                if self.editing_id == habit_id:
                    self.on_clear()
                self.refresh()
    
    def on_edit(self, row, col):
        """Handle double click on table cell - load habit for editing"""
        self.editing_id = int(self.table.item(row, 0).text())
        self.name.setText(self.table.item(row, 1).text())
        self.desc.setText(self.table.item(row, 2).text())
        
        freq_text = self.table.item(row, 4).text()
        index = self.freq.findText(freq_text)
        if index >= 0:
            self.freq.setCurrentIndex(index)
        
        # Check today's status directly from database
        today = date.today().isoformat()
        status = db_manager.get_habit_status_for_date(self.editing_id, today)
        self.check.setChecked(status == 1)
        
        self.btn_save.setText("Update")
        self.status_bar.showMessage(f"📝 Editing habit ID: {self.editing_id}", 3000)
    
    def refresh(self):
        """Refresh the habits table display - Pure CRUD, no calculations"""
        self.table.setRowCount(0)
        habits = db_manager.get_all_habits(active_only=True)
        self.table.setRowCount(len(habits))
        
        for row, habit in enumerate(habits):
            # Pure CRUD - just display raw data from database
            self.table.setItem(row, 0, QTableWidgetItem(str(habit[0])))      # ID
            self.table.setItem(row, 1, QTableWidgetItem(habit[1]))           # Name
            self.table.setItem(row, 2, QTableWidgetItem(habit[2] or ""))     # Description
            self.table.setItem(row, 3, QTableWidgetItem(habit[3]))           # Created
            self.table.setItem(row, 4, QTableWidgetItem(habit[4]))           # Frequency
        
        self.table.resizeColumnsToContents()


def main():
    """Main function to run the Desktop Habit Tracker application"""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = build_habit_tracker()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())