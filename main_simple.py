"""
Управление роботизированной ячейкой - ЧВТ 2025
Модуль А: Графический интерфейс управления
Все в одном файле для простоты запуска
"""

import sys
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QGroupBox, QPushButton, QLabel, QLineEdit, QTextEdit,
                             QTabWidget, QStatusBar, QMessageBox, QGridLayout,
                             QComboBox, QSlider, QDoubleSpinBox, QSplitter, QFrame)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QTextCursor

# ============================================================================
# КЛАСС КОНТРОЛЛЕРА РОБОТА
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
        self.program_running = False
        
    def connect(self, robot_ip="192.168.2.100"):
        """Подключение к роботу"""
        print(f"[INFO] Подключение к {robot_ip}")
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
        
    def control_gripper(self, open_gripper, speed=0.5, force=0.7):
        """Управление захватом"""
        self.gripper_open = open_gripper
        return True
        
    def move_cartesian(self, velocity):
        """Движение в картезианском пространстве"""
        if self.motors_engaged and not self.emergency_stop:
            # Обновляем позицию
            for i in range(min(len(velocity), len(self.position))):
                self.position[i] += velocity[i] * 0.05
            return True
        return False
        
    def get_status(self):
        """Получение статуса робота"""
        return {
            'connected': self.connected,
            'motors_engaged': self.motors_engaged,
            'emergency_stop': self.emergency_stop,
            'gripper_open': self.gripper_open,
            'position': self.position.copy(),
            'temperature': self.temperature.copy(),
            'program_running': self.program_running
        }
        
    def reset_errors(self):
        """Сброс ошибок"""
        self.emergency_stop = False
        return True
        
    def set_movement_style(self, style):
        """Установка стиля движения"""
        self.movement_style = style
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
        """Инициализация пользовательского интерфейса"""
        self.setWindowTitle("Управление роботизированной ячейкой - ЧВТ 2025 Липецкая область")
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
        title_label.setStyleSheet("padding: 15px; background-color: #2196F3; color: white;")
        main_layout.addWidget(title_label)
        
        # Создаем сплиттер
        splitter = QSplitter(Qt.Horizontal)
        
        # Левая панель (управление)
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        # 1. Панель подключения
        connection_group = QGroupBox(" Подключение к оборудованию")
        connection_layout = QVBoxLayout()
        
        # Поле ввода IP
        ip_layout = QHBoxLayout()
        ip_layout.addWidget(QLabel("IP робота:"))
        self.robot_ip_input = QLineEdit("192.168.2.100")
        self.robot_ip_input.setStyleSheet("padding: 5px;")
        ip_layout.addWidget(self.robot_ip_input)
        connection_layout.addLayout(ip_layout)
        
        # Кнопки подключения
        btn_layout = QHBoxLayout()
        self.connect_btn = QPushButton(" Подключиться")
        self.connect_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px; font-weight: bold;")
        self.connect_btn.clicked.connect(self.connect_to_robot)
        btn_layout.addWidget(self.connect_btn)
        
        self.disconnect_btn = QPushButton(" Отключиться")
        self.disconnect_btn.setStyleSheet("background-color: #f44336; color: white; padding: 10px; font-weight: bold;")
        self.disconnect_btn.clicked.connect(self.disconnect_robot)
        self.disconnect_btn.setEnabled(False)
        btn_layout.addWidget(self.disconnect_btn)
        
        connection_layout.addLayout(btn_layout)
        
        # Статус подключения
        self.connection_status = QLabel(" Статус: Не подключено")
        self.connection_status.setStyleSheet("font-weight: bold; padding: 5px;")
        connection_layout.addWidget(self.connection_status)
        
        connection_group.setLayout(connection_layout)
        left_layout.addWidget(connection_group)
        
        # 2. Панель основного управления
        control_group = QGroupBox(" Основное управление")
        control_layout = QGridLayout()
        
        # Кнопки управления
        self.engage_btn = QPushButton(" Включить двигатели")
        self.engage_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 12px; font-weight: bold;")
        self.engage_btn.clicked.connect(self.engage_motors)
        control_layout.addWidget(self.engage_btn, 0, 0)
        
        self.disengage_btn = QPushButton(" Выключить двигатели")
        self.disengage_btn.setStyleSheet("background-color: #f44336; color: white; padding: 12px; font-weight: bold;")
        self.disengage_btn.clicked.connect(self.disengage_motors)
        control_layout.addWidget(self.disengage_btn, 0, 1)
        
        self.emergency_btn = QPushButton(" ЭКСТРЕННАЯ ОСТАНОВКА")
        self.emergency_btn.setStyleSheet("background-color: #ff9800; color: white; padding: 15px; font-weight: bold; font-size: 14px;")
        self.emergency_btn.clicked.connect(self.emergency_stop)
        control_layout.addWidget(self.emergency_btn, 1, 0, 1, 2)
        
        self.home_btn = QPushButton(" В стартовую позицию")
        self.home_btn.setStyleSheet("background-color: #2196F3; color: white; padding: 12px; font-weight: bold;")
        self.home_btn.clicked.connect(self.move_to_home)
        control_layout.addWidget(self.home_btn, 2, 0)
        
        self.reset_btn = QPushButton(" Сброс ошибок")
        self.reset_btn.setStyleSheet("background-color: #9C27B0; color: white; padding: 12px; font-weight: bold;")
        self.reset_btn.clicked.connect(self.reset_errors)
        control_layout.addWidget(self.reset_btn, 2, 1)
        
        # Статус робота
        self.robot_status_label = QLabel(" Статус робота: Выключен")
        self.robot_status_label.setStyleSheet("font-weight: bold; padding: 10px; background-color: #ffebee;")
        control_layout.addWidget(self.robot_status_label, 3, 0, 1, 2)
        
        control_group.setLayout(control_layout)
        left_layout.addWidget(control_group)
        
        # 3. Панель ручного управления
        manual_group = QGroupBox(" Ручное управление")
        manual_layout = QVBoxLayout()
        
        # Управление захватом
        gripper_layout = QHBoxLayout()
        self.gripper_open_btn = QPushButton(" Открыть захват")
        self.gripper_open_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px;")
        self.gripper_open_btn.clicked.connect(lambda: self.control_gripper(True))
        gripper_layout.addWidget(self.gripper_open_btn)
        
        self.gripper_close_btn = QPushButton(" Закрыть захват")
        self.gripper_close_btn.setStyleSheet("background-color: #f44336; color: white; padding: 10px;")
        self.gripper_close_btn.clicked.connect(lambda: self.control_gripper(False))
        gripper_layout.addWidget(self.gripper_close_btn)
        
        manual_layout.addLayout(gripper_layout)
        
        # Параметры захвата
        params_layout = QHBoxLayout()
        params_layout.addWidget(QLabel("Скорость:"))
        
        self.gripper_speed = QDoubleSpinBox()
        self.gripper_speed.setRange(0.1, 1.0)
        self.gripper_speed.setValue(0.5)
        self.gripper_speed.setSingleStep(0.1)
        params_layout.addWidget(self.gripper_speed)
        
        params_layout.addWidget(QLabel("Сила:"))
        
        self.gripper_force = QDoubleSpinBox()
        self.gripper_force.setRange(0.1, 1.0)
        self.gripper_force.setValue(0.7)
        self.gripper_force.setSingleStep(0.1)
        params_layout.addWidget(self.gripper_force)
        
        manual_layout.addLayout(params_layout)
        
        # Стиль движения
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel("Стиль:"))
        
        self.movement_style = QComboBox()
        self.movement_style.addItems(["Линейный (Move L)", "По суставам (Move J)", "По окружности (Move C)"])
        style_layout.addWidget(self.movement_style)
        
        manual_layout.addLayout(style_layout)
        
        # Управление движением
        movement_group = QGroupBox("Направление движения")
        movement_layout = QGridLayout()
        
        # Создаем кнопки
        btn_style = "padding: 15px; font-size: 16px; font-weight: bold; min-width: 60px; min-height: 60px;"
        
        # Вверх/вниз по Z
        self.btn_z_up = QPushButton("↑ Z")
        self.btn_z_up.setStyleSheet(btn_style + "background-color: #2196F3; color: white;")
        self.btn_z_up.pressed.connect(lambda: self.start_movement('z', 1))
        self.btn_z_up.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_z_up, 0, 1)
        
        self.btn_z_down = QPushButton("↓ Z")
        self.btn_z_down.setStyleSheet(btn_style + "background-color: #2196F3; color: white;")
        self.btn_z_down.pressed.connect(lambda: self.start_movement('z', -1))
        self.btn_z_down.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_z_down, 2, 1)
        
        # Вперед/назад по Y
        self.btn_y_forward = QPushButton("↑ Y")
        self.btn_y_forward.setStyleSheet(btn_style + "background-color: #4CAF50; color: white;")
        self.btn_y_forward.pressed.connect(lambda: self.start_movement('y', 1))
        self.btn_y_forward.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_y_forward, 1, 1)
        
        self.btn_y_back = QPushButton("↓ Y")
        self.btn_y_back.setStyleSheet(btn_style + "background-color: #4CAF50; color: white;")
        self.btn_y_back.pressed.connect(lambda: self.start_movement('y', -1))
        self.btn_y_back.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_y_back, 3, 1)
        
        # Влево/вправо по X
        self.btn_x_left = QPushButton("← X")
        self.btn_x_left.setStyleSheet(btn_style + "background-color: #FF9800; color: white;")
        self.btn_x_left.pressed.connect(lambda: self.start_movement('x', -1))
        self.btn_x_left.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_x_left, 1, 0)
        
        self.btn_x_right = QPushButton("→ X")
        self.btn_x_right.setStyleSheet(btn_style + "background-color: #FF9800; color: white;")
        self.btn_x_right.pressed.connect(lambda: self.start_movement('x', 1))
        self.btn_x_right.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_x_right, 1, 2)
        
        # Вращение
        self.btn_rotate_cw = QPushButton("↻ RZ")
        self.btn_rotate_cw.setStyleSheet(btn_style + "background-color: #9C27B0; color: white;")
        self.btn_rotate_cw.pressed.connect(lambda: self.start_movement('rz', 1))
        self.btn_rotate_cw.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_rotate_cw, 2, 0)
        
        self.btn_rotate_ccw = QPushButton("↺ RZ")
        self.btn_rotate_ccw.setStyleSheet(btn_style + "background-color: #9C27B0; color: white;")
        self.btn_rotate_ccw.pressed.connect(lambda: self.start_movement('rz', -1))
        self.btn_rotate_ccw.released.connect(self.stop_movement)
        movement_layout.addWidget(self.btn_rotate_ccw, 2, 2)
        
        movement_group.setLayout(movement_layout)
        manual_layout.addWidget(movement_group)
        
        manual_group.setLayout(manual_layout)
        left_layout.addWidget(manual_group)
        
        left_layout.addStretch()
        
        # Правая панель (визуализация и логи)
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # Вкладки
        self.tab_widget = QTabWidget()
        
        # Вкладка 1: Визуализация
        vis_widget = QWidget()
        vis_layout = QVBoxLayout(vis_widget)
        
        # Статус системы
        status_group = QGroupBox(" Статус системы")
        status_layout = QVBoxLayout()
        
        self.status_text = QLabel()
        self.status_text.setFont(QFont("Courier New", 10))
        status_layout.addWidget(self.status_text)
        status_group.setLayout(status_layout)
        vis_layout.addWidget(status_group)
        
        # Позиция
        position_group = QGroupBox(" Текущая позиция")
        position_layout = QGridLayout()
        
        axes = ['X', 'Y', 'Z', 'RX', 'RY', 'RZ']
        self.position_labels = []
        
        for i, axis in enumerate(axes):
            position_layout.addWidget(QLabel(f"{axis}:"), i, 0)
            value_label = QLabel("0.000")
            value_label.setFont(QFont("Courier New", 10, QFont.Bold))
            value_label.setMinimumWidth(80)
            position_layout.addWidget(value_label, i, 1)
            self.position_labels.append(value_label)
            
        position_group.setLayout(position_layout)
        vis_layout.addWidget(position_group)
        
        self.tab_widget.addTab(vis_widget, " Визуализация")
        
        # Вкладка 2: Логи
        log_widget = QWidget()
        log_layout = QVBoxLayout(log_widget)
        
        # Управление логами
        log_control = QHBoxLayout()
        self.clear_logs_btn = QPushButton("Очистить логи")
        self.clear_logs_btn.clicked.connect(self.clear_logs)
        log_control.addWidget(self.clear_logs_btn)
        
        self.save_logs_btn = QPushButton("Сохранить логи")
        self.save_logs_btn.clicked.connect(self.save_logs)
        log_control.addWidget(self.save_logs_btn)
        
        log_control.addStretch()
        log_layout.addLayout(log_control)
        
        # Текстовое поле логов
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Courier New", 9))
        
        log_layout.addWidget(self.log_text)
        
        self.tab_widget.addTab(log_widget, " Логи")
        
        right_layout.addWidget(self.tab_widget)
        
        # Добавляем в сплиттер
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([500, 900])
        
        main_layout.addWidget(splitter)
        
        # Статус бар
        self.setup_status_bar()
        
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
        
        self.status_bar.showMessage("Готов к работе")
        
    def setup_timers(self):
        """Настройка таймеров"""
        # Таймер обновления UI
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_ui)
        self.update_timer.start(100)
        
        # Таймер движения
        self.movement_timer = QTimer()
        self.movement_timer.timeout.connect(self.apply_movement)
        
    # ============================================================================
    # ОБРАБОТЧИКИ СОБЫТИЙ
    # ============================================================================
    
    def connect_to_robot(self):
        """Подключение к роботу"""
        robot_ip = self.robot_ip_input.text()
        self.add_log("INFO", f"Подключение к {robot_ip}")
        
        if self.robot_controller.connect(robot_ip):
            self.connect_btn.setEnabled(False)
            self.disconnect_btn.setEnabled(True)
            self.connection_status.setText(" Статус: Подключено")
            self.connection_status.setStyleSheet("color: green; font-weight: bold;")
            self.add_log("SUCCESS", "Подключение установлено")
            QMessageBox.information(self, "Успех", "Подключение установлено!")
        else:
            self.add_log("ERROR", "Не удалось подключиться")
            QMessageBox.warning(self, "Ошибка", "Не удалось подключиться")
            
    def disconnect_robot(self):
        """Отключение от робота"""
        self.robot_controller.disconnect()
        self.connect_btn.setEnabled(True)
        self.disconnect_btn.setEnabled(False)
        self.connection_status.setText(" Статус: Не подключено")
        self.connection_status.setStyleSheet("color: red; font-weight: bold;")
        self.add_log("INFO", "Отключено")
        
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
        reply = QMessageBox.question(
            self, "Экстренная остановка",
            "Вы уверены, что хотите выполнить экстренную остановку?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.robot_controller.emergency_stop_command():
                self.add_log("EMERGENCY", "ЭКСТРЕННАЯ ОСТАНОВКА")
                QMessageBox.information(self, "Экстренная остановка", "Система остановлена")
            else:
                self.add_log("ERROR", "Ошибка экстренной остановки")
                
    def move_to_home(self):
        """Перемещение в стартовую позицию"""
        if self.robot_controller.move_to_home():
            self.add_log("INFO", "Перемещение в стартовую позицию")
            QMessageBox.information(self, "Успех", "Робот перемещается в стартовую позицию")
        else:
            self.add_log("ERROR", "Не удалось переместить")
            QMessageBox.warning(self, "Ошибка", "Не удалось переместить")
            
    def control_gripper(self, open_gripper):
        """Управление захватом"""
        speed = self.gripper_speed.value()
        force = self.gripper_force.value()
        
        if self.robot_controller.control_gripper(open_gripper):
            status = "открыт" if open_gripper else "закрыт"
            self.add_log("INFO", f"Захват {status} (скорость: {speed}, сила: {force})")
        else:
            self.add_log("ERROR", "Ошибка управления захватом")
            
    def start_movement(self, axis, direction):
        """Начало движения"""
        self.current_movement = (axis, direction)
        self.movement_timer.start(50)
        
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
            QMessageBox.information(self, "Успех", f"Логи сохранены в {filename}")
        except Exception as e:
            self.add_log("ERROR", f"Ошибка сохранения: {str(e)}")
            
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
        max_temp = max(status['temperature'])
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
            
        # Статус робота
        if status['emergency_stop']:
            self.robot_status_label.setText(" Статус: АВАРИЙНАЯ ОСТАНОВКА")
            self.robot_status_label.setStyleSheet("color: red; font-weight: bold; background-color: #ffebee;")
        elif status['motors_engaged']:
            self.robot_status_label.setText(" Статус: Двигатели включены")
            self.robot_status_label.setStyleSheet("color: green; font-weight: bold; background-color: #e8f5e9;")
        elif status['connected']:
            self.robot_status_label.setText(" Статус: Подключено, двигатели выключены")
            self.robot_status_label.setStyleSheet("color: orange; font-weight: bold; background-color: #fff3e0;")
        else:
            self.robot_status_label.setText(" Статус: Не подключено")
            self.robot_status_label.setStyleSheet("color: red; font-weight: bold; background-color: #ffebee;")
            
        # Обновление текста статуса
        status_text = f"""
╔════════════════════════════════════════════════════════╗
║                     СТАТУС СИСТЕМЫ                     ║
╠════════════════════════════════════════════════════════╣
║  Подключение:      {'ПОДКЛЮЧЕНО' if status['connected'] else 'ОТКЛЮЧЕНО'}          ║
║  Двигатели:        {'ВКЛЮЧЕНЫ' if status['motors_engaged'] else 'ВЫКЛЮЧЕНЫ'}        ║
║  Аварийная остановка: {'АКТИВНА' if status['emergency_stop'] else 'НЕ АКТИВНА'}    ║
║  Захват:           {'ОТКРЫТ' if status['gripper_open'] else 'ЗАКРЫТ'}            ║
║  Температура:      {max_temp:.1f}°C                                       ║
╚════════════════════════════════════════════════════════╝
        """
        self.status_text.setText(status_text)
        
    def closeEvent(self, event):
        """Обработка закрытия приложения"""
        reply = QMessageBox.question(
            self, 'Выход',
            'Вы уверены, что хотите выйти?',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.robot_controller.disconnect()
            self.add_log("INFO", "Приложение закрыто")
            event.accept()
        else:
            event.ignore()

# ============================================================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ============================================================================
def main():
    """Главная функция"""
    app = QApplication(sys.argv)
    app.setApplicationName("Robot Control System")
    app.setOrganizationName("ЧВТ 2025")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()