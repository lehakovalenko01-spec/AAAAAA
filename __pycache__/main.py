# src/main.py
import sys
import os

# Добавляем src в путь — чтобы импорты работали даже при запуске из корня
sys.path.insert(0, os.path.dirname(__file__))

from PyQt5.QtWidgets import QApplication
from gui.main_window import RobotControlGUI

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("CHT2025_RobotCell")
    win = RobotControlGUI()
    win.show()
    sys.exit(app.exec_())