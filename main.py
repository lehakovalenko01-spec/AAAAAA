


import sys
import time
import logging
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QGroupBox, QPushButton, QLabel, QLineEdit, QTextEdit,
                             QTabWidget, QStatusBar, QMessageBox, QGridLayout,
                             QComboBox, QSlider, QDoubleSpinBox, QSplitter, QFrame)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QTextCursor, QColor

# ============================================================================
# КЛАСС КОНТРОЛЛЕРА РОБОТА (СИМУЛЯЦИЯ)
# ============================================================================
class RobotController:
    """Контроллер для управления роботом"""
    
    def __init__(self):
        self.connected = False
        self.motors_engaged = False
        self.emergency_stop = False
        self.gripper_open = False
        self.position = [0.0, 0.0, 0.3, 0.0, 0.0, 0.0]
        self.temperature = [25.0, 25.0, 25.0, 25.0, 25.0, 25.0]
        
    def connect(self, robot_ip="192.168.2.100"):
        """Подключение к роботу"""
        print(f"Подключение к роботу по адресу: {robot_ip}")
        time.sleep(1)  # Имитация задержки
        self.connected = True
        return True
        
    def disconnect(self):
        """Отключение от робота"""
        self.connected = False
        self.motors_engaged = False
        return True
        
    def engage(self):
        """Включение двигателей"""
        if self.connected and not self.emergency_stop:
            self.motors_engaged = True
            return True
        return False
        
    def disengage(self):
        """Выключение двигателей"""
        self.motors_engaged = False
        return True
        
    def emergency_stop_command(self):
        """Экстренная остановка"""
        self.emergency_stop = True
        self.motors_engaged = False
        return True
        
    def move_to_home(self):
        """Перемещение в стартовую позицию"""
        if self.motors_engaged and not self.emergency_stop:
            self.position = [0.0, 0.0, 0.3, 0.0, 0.0, 0.0]
            return True
        return False
        
    def control_gripper(self, open_gripper):
        """Управление захватом"""
        self.gripper_open = open_gripper
        return True
        
    def move_cartesian(self, velocity):
        """Движение в картезианском пространстве"""
        if self.motors_engaged and not self.emergency_stop:
            # Обновляем позицию на основе скорости
            for i in range(min(len(velocity), len(self.position))):
                self.position[i] += velocity[i] * 0.1
            return True
        return False
        
    def get_status(self):
        """Получение статуса робота"""
        return {
            'connected': self.connected,
            'motors_engaged': self.motors_engaged,
            'emergency_stop': self.emergency_stop,
            'gripper_open': self.gripper_open,
            'position': self.position,
            'temperature': self.temperature
        }
        
    def reset_errors(self):
        """Сброс ошибок"""
        self.emergency_stop = False
        return True

# ============================================================================
# ГЛАВНОЕ ОКНО ПРИЛОЖЕНИЯ
# ============================================================================
class MainWindow(QMainWindow):
    """Основное окно приложения"""
    
    def __init__(self):
        super().__init__()
        self.robot_controller = RobotController()
        self.current_movement = None
        self.init_ui()
        self.setup_timers()
        
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle("Управление роботизированной ячейкой - ЧВТ 2025")
        self.setGeometry(100, 100, 1400, 800)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout(central_widget)
        
        # Заголовок
        title_label = QLabel(" СИСТЕМА УПРАВЛЕНИЯ РОБОТИЗИРОВАННОЙ ЯЧЕЙКОЙ")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("padding: 15px; background-color: #2196F3; color: white; border-radius: 5px;")
        main_layout.addWidget(title_label)
        
        # Создаем сплиттер для разделения панелей
        splitter = QSplitter(Qt.Horizontal)
        
        # ЛЕВАЯ ПАНЕЛЬ - УПРАВЛЕНИЕ
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        # 1. ПАНЕЛЬ ПОДКЛЮЧЕНИЯ
        connection_frame = self.create_connection_panel()
        left_layout.addWidget(connection_frame)
        
        # 2. ПАНЕЛЬ ОСНОВНОГО УПРАВЛЕНИЯ
        control_frame = self.create_control_panel()
        left_layout.addWidget(control_frame)
        
        # 3. ПАНЕЛЬ РУЧНОГО УПРАВЛЕНИЯ
        manual_frame = self.create_manual_panel()
        left_layout.addWidget(manual_frame)
        
        left_layout.addStretch()
        
        # ПРАВАЯ ПАНЕЛЬ - ВИЗУАЛИЗАЦИЯ И ЛОГИ
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # Вкладки
        self.tab_widget = QTabWidget()
        
        # Вкладка 1: Визуализация
        vis_tab = self.create_visualization_tab()
        self.tab_widget.addTab(vis_tab, " Визуализация")
        
        # Вкладка 2: Логи
        log_tab = self.create_logs_tab()
        self.tab_widget.addTab(log_tab, " Логи системы")
        
        right_layout.addWidget(self.tab_widget)
        
        # Добавляем в сплиттер
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([500, 900])
        
        main_layout.addWidget(splitter)
        
        # Строка статуса
        self.setup_status_bar()
        
    def create_connection_panel(self):
        """Создание панели подключения"""
        frame = QGroupBox(" Подключение к оборудованию")
        layout = QVBoxLayout()
        
        # Поля ввода IP
        ip_layout = QHBoxLayout()
        ip_layout.addWidget(QLabel("IP робота:"))
        self.robot_ip_input = QLineEdit("192.168.2.100")
        self.robot_ip_input.setStyleSheet("padding: 5px; font-family: 'Courier New';")
        ip_layout.addWidget(self.robot_ip_input)
        layout.addLayout(ip_layout)
        
        # Кнопки
        button_layout = QHBoxLayout()
        
        self.connect_btn = QPushButton(" Подключиться")
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.connect_btn.clicked.connect(self.connect_to_robot)
        button_layout.addWidget(self.connect_btn)
        
        self.disconnect_btn = QPushButton(" Отключиться")
        self.disconnect_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 10px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        self.disconnect_btn.clicked.connect(self.disconnect_robot)
        self.disconnect_btn.setEnabled(False)
        button_layout.addWidget(self.disconnect_btn)
        
        layout.addLayout(button_layout)
        
        # Статус подключения
        self.connection_status = QLabel(" Статус: Не подключено")
        self.connection_status.setStyleSheet("font-weight: bold; padding: 5px;")
        layout.addWidget(self.connection_status)
        
        frame.setLayout(layout)
        return frame
        
    def create_control_panel(self):
        """Создание панели основного управления"""
        frame = QGroupBox(" Основное управление")
        layout = QGridLayout()
        
        # Кнопка включения двигателей
        self.engage_btn = QPushButton(" ВКЛЮЧИТЬ ДВИГАТЕЛИ")
        self.engage_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 12px;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.engage_btn.clicked.connect(self.engage_motors)
        layout.addWidget(self.engage_btn, 0, 0)
        
        # Кнопка выключения двигателей
        self.disengage_btn = QPushButton(" ВЫКЛЮЧИТЬ ДВИГАТЕЛИ")
        self.disengage_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 12px;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        self.disengage_btn.clicked.connect(self.disengage_motors)
        layout.addWidget(self.disengage_btn, 0, 1)
        
        # Кнопка экстренной остановки
        self.emergency_btn = QPushButton(" ЭКСТРЕННАЯ ОСТАНОВКА")
        self.emergency_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff9800;
                color: white;
                padding: 15px;
                font-weight: bold;
                font-size: 16px;
                border-radius: 5px;
                border: 2px solid #e68900;
            }
            QPushButton:hover {
                background-color: #e68900;
            }
        """)
        self.emergency_btn.clicked.connect(self.emergency_stop)
        layout.addWidget(self.emergency_btn, 1, 0, 1, 2)
        
        # Кнопка перемещения в стартовую позицию
        self.home_btn = QPushButton(" В СТАРТОВУЮ ПОЗИЦИЮ")
        self.home_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 12px;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        self.home_btn.clicked.connect(self.move_to_home)
        layout.addWidget(self.home_btn, 2, 0)
        
        # Кнопка сброса ошибок
        self.reset_btn = QPushButton(" СБРОС ОШИБОК")
        self.reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                padding: 12px;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #7b1fa2;
            }
        """)
        self.reset_btn.clicked.connect(self.reset_errors)
        layout.addWidget(self.reset_btn, 2, 1)
        
        # Отображение статуса робота
        self.robot_status_display = QLabel(" Статус робота: ВЫКЛЮЧЕН")
        self.robot_status_display.setStyleSheet("""
            QLabel {
                font-weight: bold;
                padding: 10px;
                background-color: #ffebee;
                color: #c62828;
                border-radius: 5px;
                border: 1px solid #ffcdd2;
            }
        """)
        layout.addWidget(self.robot_status_display, 3, 0, 1, 2)
        
        frame.setLayout(layout)
        return frame
        
    def create_manual_panel(self):
        """Создание панели ручного управления"""
        frame = QGroupBox(" Ручное управление")
        layout = QVBoxLayout()
        
        # Управление захватом
        gripper_group = QGroupBox("Управление захватом")
        gripper_layout = QVBoxLayout()
        
        # Кнопки захвата
        gripper_btn_layout = QHBoxLayout()
        self.gripper_open_btn = QPushButton(" ОТКРЫТЬ ЗАХВАТ")
        self.gripper_open_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.gripper_open_btn.clicked.connect(lambda: self.control_gripper(True))
        gripper_btn_layout.addWidget(self.gripper_open_btn)
        
        self.gripper_close_btn = QPushButton(" ЗАКРЫТЬ ЗАХВАТ")
        self.gripper_close_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                padding: 10px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.gripper_close_btn.clicked.connect(lambda: self.control_gripper(False))
        gripper_btn_layout.addWidget(self.gripper_close_btn)
        
        gripper_layout.addLayout(gripper_btn_layout)
        
        # Параметры захвата
        params_layout = QGridLayout()
        params_layout.addWidget(QLabel("Скорость захвата:"), 0, 0)
        
        self.gripper_speed = QDoubleSpinBox()
        self.gripper_speed.setRange(0.1, 1.0)
        self.gripper_speed.setValue(0.5)
        self.gripper_speed.setSingleStep(0.1)
        self.gripper_speed.setStyleSheet("padding: 5px;")
        params_layout.addWidget(self.gripper_speed, 0, 1)
        
        params_layout.addWidget(QLabel("Сила захвата:"), 1, 0)
        
        self.gripper_force = QDoubleSpinBox()
        self.gripper_force.setRange(0.1, 1.0)
        self.gripper_force.setValue(0.7)
        self.gripper_force.setSingleStep(0.1)
        self.gripper_force.setStyleSheet("padding: 5px;")
        params_layout.addWidget(self.gripper_force, 1, 1)
        
        gripper_layout.addLayout(params_layout)
        gripper_group.setLayout(gripper_layout)
        layout.addWidget(gripper_group)
        
        # Стиль движения
        style_group = QGroupBox("Стиль движения")
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel("Режим:"))
        
        self.movement_style = QComboBox()
        self.movement_style.addItems(["Линейный (Move L)", "По суставам (Move J)", "По окружности (Move C)"])
        self.movement_style.setStyleSheet("padding: 5px;")
        style_layout.addWidget(self.movement_style)
        
        style_group.setLayout(style_layout)
        layout.addWidget(style_group)
        
        # Управление движением
        movement_group = QGroupBox("Управление движением")
        movement_layout = QGridLayout()
        
        # Создаем кнопки управления
        movement_style = """
            QPushButton {
                padding: 15px;
                font-size: 18px;
                font-weight: bold;
                min-width: 60px;
                min-height: 60px;
                border-radius: 10px;
            }
        """
        
        # Кнопки направления
        self.btn_x_left = QPushButton("← X")
        self.btn_x_left.setStyleSheet(movement_style + "background-color: #FF9800; color: white;")
        self.btn_x_left.pressed.connect(lambda: self.start_movement('x', -1))
        self.btn_x_left.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_x_left, 1, 0)
        
        self.btn_x_right = QPushButton("X →")
        self.btn_x_right.setStyleSheet(movement_style + "background-color: #FF9800; color: white;")
        self.btn_x_right.pressed.connect(lambda: self.start_movement('x', 1))
        self.btn_x_right.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_x_right, 1, 2)
        
        self.btn_y_forward = QPushButton("↑ Y")
        self.btn_y_forward.setStyleSheet(movement_style + "background-color: #4CAF50; color: white;")
        self.btn_y_forward.pressed.connect(lambda: self.start_movement('y', 1))
        self.btn_y_forward.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_y_forward, 0, 1)
        
        self.btn_y_back = QPushButton("Y ↓")
        self.btn_y_back.setStyleSheet(movement_style + "background-color: #4CAF50; color: white;")
        self.btn_y_back.pressed.connect(lambda: self.start_movement('y', -1))
        self.btn_y_back.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_y_back, 2, 1)
        
        self.btn_z_up = QPushButton("↑ Z")
        self.btn_z_up.setStyleSheet(movement_style + "background-color: #2196F3; color: white;")
        self.btn_z_up.pressed.connect(lambda: self.start_movement('z', 1))
        self.btn_z_up.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_z_up, 0, 0)
        
        self.btn_z_down = QPushButton("Z ↓")
        self.btn_z_down.setStyleSheet(movement_style + "background-color: #2196F3; color: white;")
        self.btn_z_down.pressed.connect(lambda: self.start_movement('z', -1))
        self.btn_z_down.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_z_down, 2, 2)
        
        self.btn_rotate_cw = QPushButton("↻ RZ")
        self.btn_rotate_cw.setStyleSheet(movement_style + "background-color: #9C27B0; color: white;")
        self.btn_rotate_cw.pressed.connect(lambda: self.start_movement('rz', 1))
        self.btn_rotate_cw.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_rotate_cw, 2, 0)
        
        self.btn_rotate_ccw = QPushButton("↺ RZ")
        self.btn_rotate_ccw.setStyleSheet(movement_style + "background-color: #9C27B0; color: white;")
        self.btn_rotate_ccw.pressed.connect(lambda: self.start_movement('rz', -1))
        self.btn_rotate_ccw.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_rotate_ccw, 0, 2)
        
        movement_group.setLayout(movement_layout)
        layout.addWidget(movement_group)
        
        frame.setLayout(layout)
        return frame
        
    def create_visualization_tab(self):
        """Создание вкладки визуализации"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Статус системы
        status_frame = QGroupBox(" Статус системы")
        status_layout = QVBoxLayout()
        
        self.status_text = QLabel()
        self.status_text.setFont(QFont("Courier New", 10))
        self.status_text.setStyleSheet("""
            QLabel {
                background-color: #f5f5f5;
                padding: 10px;
                border-radius: 5px;
                font-family: 'Courier New';
            }
        """)
        status_layout.addWidget(self.status_text)
        status_frame.setLayout(status_layout)
        layout.addWidget(status_frame)
        
        # Текущая позиция
        position_frame = QGroupBox(" Текущая позиция")
        position_layout = QGridLayout()
        
        axes = ['X', 'Y', 'Z', 'RX', 'RY', 'RZ']
        self.position_labels = []
        
        for i, axis in enumerate(axes):
            position_layout.addWidget(QLabel(f"{axis}:"), i, 0)
            value_label = QLabel("0.000")
            value_label.setFont(QFont("Courier New", 10, QFont.Bold))
            value_label.setStyleSheet("background-color: #e3f2fd; padding: 5px; border-radius: 3px;")
            value_label.setAlignment(Qt.AlignRight)
            value_label.setMinimumWidth(80)
            position_layout.addWidget(value_label, i, 1)
            self.position_labels.append(value_label)
            
        position_frame.setLayout(position_layout)
        layout.addWidget(position_frame)
        
        # Температура двигателей
        temp_frame = QGroupBox(" Температура двигателей")
        temp_layout = QVBoxLayout()
        
        self.temp_bars = []
        motor_names = ['Двигатель 1', 'Двигатель 2', 'Двигатель 3', 'Двигатель 4', 'Двигатель 5', 'Двигатель 6']
        
        for i, name in enumerate(motor_names):
            motor_layout = QHBoxLayout()
            motor_layout.addWidget(QLabel(f"{name}:"))
            
            temp_label = QLabel("25.0°C")
            temp_label.setFont(QFont("Arial", 9))
            motor_layout.addWidget(temp_label)
            self.temp_bars.append(temp_label)
            
            temp_layout.addLayout(motor_layout)
            
        temp_frame.setLayout(temp_layout)
        layout.addWidget(temp_frame)
        
        layout.addStretch()
        return widget
        
    def create_logs_tab(self):
        """Создание вкладки логов"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Панель управления логами
        control_frame = QFrame()
        control_layout = QHBoxLayout(control_frame)
        
        self.clear_logs_btn = QPushButton(" Очистить логи")
        self.clear_logs_btn.clicked.connect(self.clear_logs)
        control_layout.addWidget(self.clear_logs_btn)
        
        self.save_logs_btn = QPushButton(" Сохранить логи")
        self.save_logs_btn.clicked.connect(self.save_logs)
        control_layout.addWidget(self.save_logs_btn)
        
        control_layout.addStretch()
        
        layout.addWidget(control_frame)
        
        # Текстовое поле для логов
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Courier New", 9))
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #2b2b2b;
                color: #f8f8f2;
                border: 1px solid #444;
            }
        """)
        
        layout.addWidget(self.log_text)
        
        return widget
        
    def setup_status_bar(self):
        """Настройка строки статуса"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # Индикаторы
        self.safety_indicator = QLabel(" Безопасность: OK")
        self.temp_indicator = QLabel(" Температура: 25°C")
        self.mode_indicator = QLabel(" Режим: Ручной")
        
        self.status_bar.addPermanentWidget(self.safety_indicator)
        self.status_bar.addPermanentWidget(self.temp_indicator)
        self.status_bar.addPermanentWidget(self.mode_indicator)
        
        self.status_bar.showMessage("Готов к работе. Нажмите 'Подключиться' для начала.")
        
    def setup_timers(self):
        """Настройка таймеров"""
        # Таймер обновления UI
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_ui)
        self.update_timer.start(100)  # 10 FPS
        
        # Таймер движения
        self.movement_timer = QTimer()
        self.movement_timer.timeout.connect(self.apply_movement)
        
    # ============================================================================
    # ОБРАБОТЧИКИ СОБЫТИЙ
    # ============================================================================
    def connect_to_robot(self):
        """Подключение к роботу"""
        robot_ip = self.robot_ip_input.text()
        self.add_log("INFO", f"Попытка подключения к {robot_ip}")
        
        if self.robot_controller.connect(robot_ip):
            self.connect_btn.setEnabled(False)
            self.disconnect_btn.setEnabled(True)
            self.connection_status.setText(" Статус: Подключено")
            self.connection_status.setStyleSheet("color: green; font-weight: bold;")
            self.add_log("SUCCESS", "Подключение установлено")
            QMessageBox.information(self, "Успех", "Подключение к роботу установлено!")
        else:
            self.add_log("ERROR", "Не удалось подключиться")
            QMessageBox.warning(self, "Ошибка", "Не удалось подключиться к роботу")
            
    def disconnect_robot(self):
        """Отключение от робота"""
        self.robot_controller.disconnect()
        self.connect_btn.setEnabled(True)
        self.disconnect_btn.setEnabled(False)
        self.connection_status.setText(" Статус: Не подключено")
        self.connection_status.setStyleSheet("color: red; font-weight: bold;")
        self.add_log("INFO", "Отключение от робота")
        
    def engage_motors(self):
        """Включение двигателей"""
        if self.robot_controller.engage():
            self.add_log("INFO", "Двигатели включены")
            QMessageBox.information(self, "Успех", "Двигатели включены")
        else:
            self.add_log("ERROR", "Не удалось включить двигатели")
            QMessageBox.warning(self, "Ошибка", "Не удалось включить двигатели")
            
    def disengage_motors(self):
        """Выключение двигателей"""
        if self.robot_controller.disengage():
            self.add_log("INFO", "Двигатели выключены")
            QMessageBox.information(self, "Успех", "Двигатели выключены")
        else:
            self.add_log("ERROR", "Не удалось выключить двигатели")
            
    def emergency_stop(self):
        """Экстренная остановка"""
        reply = QMessageBox.warning(
            self, "Экстренная остановка",
            "ВНИМАНИЕ! Вы активируете экстренную остановку.\n\n"
            "Все системы будут немедленно остановлены.\n"
            "Продолжить?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.robot_controller.emergency_stop_command():
                self.add_log("EMERGENCY", "АКТИВИРОВАНА ЭКСТРЕННАЯ ОСТАНОВКА")
                QMessageBox.information(self, "Экстренная остановка", 
                                      "Система переведена в режим экстренной остановки")
            else:
                self.add_log("ERROR", "Не удалось выполнить экстренную остановку")
                
    def move_to_home(self):
        """Перемещение в стартовую позицию"""
        if self.robot_controller.move_to_home():
            self.add_log("INFO", "Перемещение в стартовую позицию")
            QMessageBox.information(self, "Успех", "Робот перемещается в стартовую позицию")
        else:
            self.add_log("ERROR", "Не удалось переместить в стартовую позицию")
            QMessageBox.warning(self, "Ошибка", "Не удалось выполнить перемещение")
            
    def control_gripper(self, open_gripper):
        """Управление захватом"""
        speed = self.gripper_speed.value()
        force = self.gripper_force.value()
        
        if self.robot_controller.control_gripper(open_gripper):
            status = "открыт" if open_gripper else "закрыт"
            self.add_log("INFO", f"Захват {status} (скорость: {speed}, сила: {force})")
        else:
            self.add_log("ERROR", "Не удалось управлять захватом")
            
    def start_movement(self, axis, direction):
        """Начало движения"""
        self.current_movement = (axis, direction)
        self.movement_timer.start(50)  # 20 FPS
        
    def stop_movement(self):
        """Остановка движения"""
        self.current_movement = None
        self.movement_timer.stop()
        
    def apply_movement(self):
        """Применение движения"""
        if self.current_movement:
            axis, direction = self.current_movement
            speed = 0.01
            
            velocity = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
            
            if axis == 'x':
                velocity[0] = direction * speed
            elif axis == 'y':
                velocity[1] = direction * speed
            elif axis == 'z':
                velocity[2] = direction * speed
            elif axis == 'rz':
                velocity[5] = direction * speed
                
            self.robot_controller.move_cartesian(velocity)
            
    def reset_errors(self):
        """Сброс ошибок"""
        if self.robot_controller.reset_errors():
            self.add_log("INFO", "Ошибки сброшены")
            QMessageBox.information(self, "Успех", "Ошибки сброшены")
        else:
            self.add_log("ERROR", "Не удалось сбросить ошибки")
            
    def clear_logs(self):
        """Очистка логов"""
        self.log_text.clear()
        self.add_log("INFO", "Логи очищены")
        
    def save_logs(self):
        """Сохранение логов"""
        try:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"robot_logs_{timestamp}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.log_text.toPlainText())
                
            self.add_log("INFO", f"Логи сохранены в {filename}")
            QMessageBox.information(self, "Успех", f"Логи сохранены в файл:\n{filename}")
        except Exception as e:
            self.add_log("ERROR", f"Ошибка сохранения логов: {str(e)}")
            
    def add_log(self, level, message):
        """Добавление записи в лог"""
        timestamp = time.strftime("%H:%M:%S")
        
        # Цвета для разных уровней
        colors = {
            'INFO': '#4CAF50',
            'SUCCESS': '#4CAF50',
            'WARNING': '#FF9800',
            'ERROR': '#f44336',
            'EMERGENCY': '#ff0000'
        }
        
        color = colors.get(level, '#FFFFFF')
        log_entry = f'<span style="color: #888;">[{timestamp}]</span> <span style="color: {color}; font-weight: bold;">[{level}]</span> {message}'
        
        self.log_text.append(log_entry)
        
        # Автопрокрутка
        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.log_text.setTextCursor(cursor)
        
    def update_ui(self):
        """Обновление пользовательского интерфейса"""
        status = self.robot_controller.get_status()
        
        # Обновление позиции
        for i, label in enumerate(self.position_labels):
            if i < len(status['position']):
                label.setText(f"{status['position'][i]:.3f}")
                
        # Обновление температуры
        max_temp = 25.0
        for i, temp_label in enumerate(self.temp_bars):
            if i < len(status['temperature']):
                temp = status['temperature'][i]
                temp_label.setText(f"{temp:.1f}°C")
                if temp > max_temp:
                    max_temp = temp
                    
                # Цветовая индикация
                if temp > 70:
                    temp_label.setStyleSheet("color: red; font-weight: bold;")
                elif temp > 60:
                    temp_label.setStyleSheet("color: orange; font-weight: bold;")
                else:
                    temp_label.setStyleSheet("color: green;")
                    
        # Обновление индикаторов
        self.temp_indicator.setText(f" Температура: {max_temp:.1f}°C")
        if max_temp > 70:
            self.temp_indicator.setStyleSheet("color: red; font-weight: bold;")
        elif max_temp > 60:
            self.temp_indicator.setStyleSheet("color: orange; font-weight: bold;")
        else:
            self.temp_indicator.setStyleSheet("color: green;")
            
        # Статус безопасности
        if status['emergency_stop']:
            self.safety_indicator.setText(" Безопасность: АВАРИЯ")
            self.safety_indicator.setStyleSheet("color: red; font-weight: bold;")
        else:
            self.safety_indicator.setText(" Безопасность: OK")
            self.safety_indicator.setStyleSheet("color: green; font-weight: bold;")
            