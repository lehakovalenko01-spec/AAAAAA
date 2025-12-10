"""
Основное окно приложения
"""

import sys
import logging
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QTabWidget, QStatusBar, QMessageBox, QSplitter,
                             QLabel)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QIcon, QFont

# Импорты из нашего проекта
from .connection_panel import ConnectionPanel
from .control_panel import ControlPanel
from .manual_panel import ManualPanel
from .visualization_panel import VisualizationPanel
from .logs_panel import LogsPanel
from ..robot.controller import RobotController
from ..robot.safety import SafetyMonitor

class MainWindow(QMainWindow):
    """Основное окно приложения"""
    
    update_status_signal = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        
        # Инициализация контроллеров
        self.robot_controller = RobotController()
        self.safety_monitor = SafetyMonitor()
        
        self.init_ui()
        self.setup_timers()
        self.setup_logging()
        
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        self.setWindowTitle("Управление роботизированной ячейкой - ЧВТ 2025 Липецкая область")
        self.setGeometry(100, 100, 1400, 800)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout(central_widget)
        
        # Заголовок
        title_label = QLabel("СИСТЕМА УПРАВЛЕНИЯ РОБОТИЗИРОВАННОЙ ЯЧЕЙКОЙ")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("padding: 10px; background-color: #2196F3; color: white;")
        main_layout.addWidget(title_label)
        
        # Создаем сплиттер
        splitter = QSplitter(Qt.Horizontal)
        
        # Левая панель (управление)
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        # Панель подключения
        self.connection_panel = ConnectionPanel(self.robot_controller)
        left_layout.addWidget(self.connection_panel)
        
        # Панель основного управления
        self.control_panel = ControlPanel(self.robot_controller, self.safety_monitor)
        left_layout.addWidget(self.control_panel)
        
        # Панель ручного управления
        self.manual_panel = ManualPanel(self.robot_controller)
        left_layout.addWidget(self.manual_panel)
        
        left_layout.addStretch()
        
        # Правая панель (визуализация и логи)
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # Вкладки
        self.tab_widget = QTabWidget()
        
        # Панель визуализации
        self.visualization_panel = VisualizationPanel(self.robot_controller, self.safety_monitor)
        self.tab_widget.addTab(self.visualization_panel, " Визуализация")
        
        # Панель логов
        self.logs_panel = LogsPanel()
        self.tab_widget.addTab(self.logs_panel, " Логи")
        
        right_layout.addWidget(self.tab_widget)
        
        # Добавляем виджеты в сплиттер
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([500, 900])
        
        main_layout.addWidget(splitter)
        
        # Статус бар
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # Создаем виджеты для статус бара
        self.connection_status = QLabel(" Не подключено")
        self.robot_status = QLabel(" Робот: Выключен")
        self.safety_status = QLabel(" Безопасность: OK")
        
        self.status_bar.addPermanentWidget(self.connection_status)
        self.status_bar.addPermanentWidget(self.robot_status)
        self.status_bar.addPermanentWidget(self.safety_status)
        
        self.status_bar.showMessage("Готов к работе")
        
    def setup_timers(self):
        """Настройка таймеров"""
        # Таймер обновления состояния
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_system_status)
        self.update_timer.start(100)  # 10 раз в секунду
        
        # Таймер обновления GUI
        self.gui_timer = QTimer()
        self.gui_timer.timeout.connect(self.update_gui)
        self.gui_timer.start(500)  # 2 раза в секунду
        
    def setup_logging(self):
        """Настройка логирования"""
        # Направляем логи в нашу панель
        gui_handler = GuiLogHandler(self.logs_panel.add_log)
        gui_handler.setLevel(logging.INFO)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        gui_handler.setFormatter(formatter)
        
        logging.getLogger().addHandler(gui_handler)
        logging.getLogger().setLevel(logging.INFO)
        
    def update_system_status(self):
        """Обновление состояния системы"""
        try:
            # Получаем статус робота
            status = self.robot_controller.get_status()
            
            # Проверяем безопасность
            safety_ok, safety_msg = self.safety_monitor.check_position(status.position)
            temp_ok, temp_msg = self.safety_monitor.check_temperature(status.temperature)
            
            # Если нарушена безопасность - предпринимаем действия
            if not safety_ok or not temp_ok:
                self.robot_controller.emergency_stop()
                error_msg = f"{safety_msg if not safety_ok else ''} {temp_msg if not temp_ok else ''}"
                self.logs_panel.add_log("ERROR", f"Нарушение безопасности: {error_msg}")
                
        except Exception as e:
            logging.error(f"Ошибка обновления статуса: {str(e)}")
            
    def update_gui(self):
        """Обновление графического интерфейса"""
        try:
            status = self.robot_controller.get_status()
            safety_status = self.safety_monitor.get_safety_status()
            
            # Обновление статус бара
            self.update_status_bar(status, safety_status)
            
            # Обновление панелей
            self.control_panel.update_display(status)
            self.manual_panel.update_display(status)
            self.visualization_panel.update_display(status, safety_status)
            
        except Exception as e:
            logging.error(f"Ошибка обновления GUI: {str(e)}")
            
    def update_status_bar(self, status, safety_status):
        """Обновление строки статуса"""
        # Статус подключения
        if status.mode.value == "Отключен":
            self.connection_status.setText(" Не подключено")
            self.connection_status.setStyleSheet("color: red; font-weight: bold;")
        else:
            self.connection_status.setText(" Подключено")
            self.connection_status.setStyleSheet("color: green; font-weight: bold;")
            
        # Статус робота
        robot_text = f" {status.mode.value}"
        if status.mode.value == "АВАРИЙНАЯ ОСТАНОВКА":
            self.robot_status.setText(f" {status.mode.value}")
            self.robot_status.setStyleSheet("color: red; font-weight: bold;")
        elif status.mode.value == "Двигатели включены":
            self.robot_status.setText(f" {status.mode.value}")
            self.robot_status.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.robot_status.setText(f" {status.mode.value}")
            self.robot_status.setStyleSheet("color: orange; font-weight: bold;")
            
        # Статус безопасности
        if safety_status['all_ok']:
            self.safety_status.setText(" Безопасность: OK")
            self.safety_status.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.safety_status.setText(" Безопасность: ОШИБКА")
            self.safety_status.setStyleSheet("color: red; font-weight: bold;")
            
    def closeEvent(self, event):
        """Обработка закрытия приложения"""
        reply = QMessageBox.question(
            self, 'Выход',
            'Вы уверены, что хотите выйти? Все подключения будут закрыты.',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.robot_controller.disconnect()
                logging.info("Приложение закрыто")
            except Exception as e:
                logging.error(f"Ошибка при закрытии: {str(e)}")
            event.accept()
        else:
            event.ignore()

class GuiLogHandler(logging.Handler):
    """Кастомный хендлер для логирования в GUI"""
    
    def __init__(self, callback):
        super().__init__()
        self.callback = callback
        
    def emit(self, record):
        """Передача лог-сообщения в GUI"""
        self.callback(record.levelname, record.getMessage())