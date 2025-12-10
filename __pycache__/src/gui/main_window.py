# src/gui/main_window.py
import sys
import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QComboBox, QGroupBox, QGridLayout,
    QMessageBox, QTabWidget, QSplitter
)
from PyQt5.QtCore import Qt, QTimer, pyqtSlot
from PyQt5.QtGui import QFont

# Импорты из нашего проекта
from robot.api_client import MotionCoreAPI
from robot.safety import SafetyMonitor
from vision.camera import DualCameraStream
from logger.system_logger import SystemLogger


class RobotControlGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CHT-2025: Роботизированная ячейка — Модули А–Г")
        self.resize(1200, 800)

        # Подсистемы
        self.api = MotionCoreAPI()
        self.safety = SafetyMonitor(self.api)
        self.logger = SystemLogger()
        self.cameras = DualCameraStream()  # стационарная + на манипуляторе

        # Таймеры
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(500)  # 2 Гц

        self.video_timer = QTimer()
        self.video_timer.timeout.connect(self.update_video)
        self.video_timer.start(100)   # 10 Гц

        self.logger.set_gui_callback(self.append_log)

        self.init_ui()
        self.connect_to_robot()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()

        # Верх: управление + безопасность
        layout.addWidget(self.create_control_panel())
        layout.addWidget(self.create_safety_panel())

        # Центр: вкладки — Основное / Зрение / ИИ
        tabs = QTabWidget()
        tabs.addTab(self.create_main_tab(), "Управление")
        tabs.addTab(self.create_vision_tab(), "Техническое зрение (Модуль В)")
        tabs.addTab(self.create_ai_tab(), "ИИ (Модуль Г)")
        layout.addWidget(tabs)

        # Низ: логи
        layout.addWidget(self.create_log_panel())

        central.setLayout(layout)

    # === Панель управления (Модуль А) ===
    def create_control_panel(self):
        group = QGroupBox("Управление (Модуль А)")
        layout = QGridLayout()

        # Кнопки состояния
        self.btn_start = QPushButton("▶ Включить")
        self.btn_pause = QPushButton("⏸ Пауза")
        self.btn_resume = QPushButton("▶ Продолжить")
        self.btn_stop = QPushButton("⏹ Выключить")

        for btn in [self.btn_start, self.btn_pause, self.btn_resume, self.btn_stop]:
            btn.setFont(QFont("Arial", 11))
            btn.setMinimumHeight(45)
        self.btn_start.clicked.connect(self.on_start)
        self.btn_pause.clicked.connect(self.on_pause)
        self.btn_resume.clicked.connect(self.on_resume)
        self.btn_stop.clicked.connect(self.on_stop)

        layout.addWidget(self.btn_start, 0, 0)
        layout.addWidget(self.btn_pause, 0, 1)
        layout.addWidget(self.btn_resume, 0, 2)
        layout.addWidget(self.btn_stop, 0, 3)

        # Захват
        self.btn_open = QPushButton("🔓 Открыть")
        self.btn_close = QPushButton("🔒 Закрыть")
        self.lbl_gripper = QLabel("Статус захвата: —")
        self.lbl_gripper.setFont(QFont("Courier", 11))
        self.btn_open.clicked.connect(self.on_grip_open)
        self.btn_close.clicked.connect(self.on_grip_close)

        layout.addWidget(self.btn_open, 1, 0)
        layout.addWidget(self.btn_close, 1, 1)
        layout.addWidget(self.lbl_gripper, 1, 2, 1, 2)

        group.setLayout(layout)
        return group

    # === Экстренные действия (Модуль А + Б) ===
    def create_safety_panel(self):
        group = QGroupBox("Экстренные действия и безопасность")
        layout = QHBoxLayout()

        self.btn_emergency = QPushButton("❗❗ ЭКСТРЕННАЯ ОСТАНОВКА")
        self.btn_emergency.setStyleSheet("background-color: #d32f2f; color: white; font-weight: bold;")
        self.btn_emergency.setFont(QFont("Arial", 13))
        self.btn_emergency.setMinimumHeight(50)
        self.btn_emergency.clicked.connect(self.on_emergency)

        self.btn_reset = QPushButton("🔄 Сброс аварии")
        self.btn_home = QPushButton("⌂ В стартовую позицию")
        self.btn_reset.clicked.connect(self.on_reset)
        self.btn_home.clicked.connect(self.on_home)

        for btn in [self.btn_reset, self.btn_home]:
            btn.setFont(QFont("Arial", 11))
            btn.setMinimumHeight(45)

        layout.addWidget(self.btn_emergency)
        layout.addWidget(self.btn_reset)
        layout.addWidget(self.btn_home)
        group.setLayout(layout)
        return group

    # === Основная вкладка: параметры, движение, статусы ===
    def create_main_tab(self):
        widget = QWidget()
        layout = QGridLayout()

        # Стиль движения
        lbl_style = QLabel("Стиль движения:")
        self.combo_style = QComboBox()
        self.combo_style.addItems(["MoveJ (по суставам)", "MoveL (по прямой)"])
        self.combo_style.setFont(QFont("Arial", 11))

        # Сила захвата
        lbl_force = QLabel("Сила захвата:")
        self.lbl_force = QLabel("100%")

        # Статусы
        self.lbl_state = QLabel("Состояние: —")
        self.lbl_coords = QLabel("TCP: —")
        self.lbl_motors = QLabel("Моторы: —")

        for lbl in [self.lbl_state, self.lbl_coords, self.lbl_motors]:
            lbl.setFont(QFont("Courier", 10))

        layout.addWidget(lbl_style, 0, 0)
        layout.addWidget(self.combo_style, 0, 1)
        layout.addWidget(lbl_force, 0, 2)
        layout.addWidget(self.lbl_force, 0, 3)
        layout.addWidget(self.lbl_state, 1, 0, 1, 4)
        layout.addWidget(self.lbl_coords, 2, 0, 1, 4)
        layout.addWidget(self.lbl_motors, 3, 0, 1, 4)

        widget.setLayout(layout)
        return widget

    # === Вкладка технического зрения (Модуль В) ===
    def create_vision_tab(self):
        from PyQt5.QtGui import QImage, QPixmap
        self.vision_display1 = QLabel("Камера 1")
        self.vision_display2 = QLabel("Камера 2")
        self.vision_display3 = QLabel("Обработка")

        for lbl in [self.vision_display1, self.vision_display2, self.vision_display3]:
            lbl.setMinimumSize(320, 240)
            lbl.setStyleSheet("background-color: #333; color: white;")

        layout = QHBoxLayout()
        layout.addWidget(self.vision_display1)
        layout.addWidget(self.vision_display2)
        layout.addWidget(self.vision_display3)

        widget = QWidget()
        widget.setLayout(layout)
        return widget

    # === Вкладка ИИ (Модуль Г) ===
    def create_ai_tab(self):
        layout = QVBoxLayout()
        self.lbl_ai_stats = QLabel("ИИ: не загружена модель")
        self.lbl_ai_stats.setFont(QFont("Courier", 10))
        layout.addWidget(self.lbl_ai_stats)

        btn_train = QPushButton("▶ Собрать датасет и обучить модель (Модуль Г)")
        btn_train.clicked.connect(self.on_train_ai)
        layout.addWidget(btn_train)

        widget = QWidget()
        widget.setLayout(layout)
        return widget

    # === Логи ===
    def create_log_panel(self):
        group = QGroupBox("Логи (реальное время)")
        layout = QVBoxLayout()

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setFont(QFont("Courier", 9))
        self.log_view.setMaximumHeight(150)
        layout.addWidget(self.log_view)

        self.btn_save_log = QPushButton("💾 Сохранить лог в файл")
        self.btn_save_log.clicked.connect(self.save_log)
        layout.addWidget(self.btn_save_log)

        group.setLayout(layout)
        return group

    # === Подключение ===
    def connect_to_robot(self):
        if self.api.connect():
            self.log("✅ Подключение к роботу установлено")
            self.lbl_state.setText("Состояние: Готов")
        else:
            self.log("❌ Не удалось подключиться")
            self.lbl_state.setText("Состояние: Ошибка")

    # === Обработчики (Модуль А) ===
    @pyqtSlot()
    def on_start(self): self._safe_call(self.api.start, "▶ Включено")
    @pyqtSlot()
    def on_pause(self): self._safe_call(self.api.pause, "⏸ Пауза")
    @pyqtSlot()
    def on_resume(self): self._safe_call(self.api.resume, "▶ Возобновлено")
    @pyqtSlot()
    def on_stop(self): self._safe_call(self.api.stop, "⏹ Остановлено")
    @pyqtSlot()
    def on_emergency(self):
        self.safety.trigger_emergency_stop()
        self.log("❗❗ ЭКСТРЕННАЯ ОСТАНОВКА — АКТИВИРОВАНА!")
        self.lbl_state.setText("Состояние: АВАРИЯ!")
    @pyqtSlot()
    def on_reset(self):
        if self.safety.reset_fault():
            self.log("✅ Авария сброшена")
            self.lbl_state.setText("Состояние: Готов")
    @pyqtSlot()
    def on_home(self): self._safe_call(self.api.move_to_home, "⌂ Домой")
    @pyqtSlot()
    def on_grip_open(self):
        self._safe_call(self.api.gripper_open, "🔓 Захват открыт")
        self.lbl_gripper.setText("Статус захвата: Открыт")
    @pyqtSlot()
    def on_grip_close(self):
        self._safe_call(self.api.gripper_close, "🔒 Захват закрыт")
        self.lbl_gripper.setText("Статус захвата: Закрыт")

    def _safe_call(self, func, msg):
        try:
            func()
            self.log(msg)
        except Exception as e:
            self.log(f"⚠️ Ошибка: {e}")
            QMessageBox.warning(self, "Ошибка", str(e))

    @pyqtSlot()
    def on_train_ai(self):
        self.log("▶ Сбор датасета и обучение модели запущено...")
        # В реальности — вызов ai/dataset_collector.py + model_trainer.py
        # Здесь — имитация
        self.lbl_ai_stats.setText("ИИ: обучение... (10/100 эпох)")
        QTimer.singleShot(3000, lambda: self.lbl_ai_stats.setText("ИИ: модель обучена (YOLOv8-nano, 92% mAP)"))

    # === Обновление статуса (Модуль А) ===
    @pyqtSlot()
    def update_status(self):
        if not self.api.is_connected:
            return
        try:
            coords = self.api.get_tcp_pose()
            status = self.api.get_robot_status()
            motors = self.api.get_motor_states()

            self.lbl_state.setText(f"Состояние: {status}")
            if coords:
                x, y, z = coords[0], coords[1], coords[2]
                self.lbl_coords.setText(f"TCP: X={x:.3f}, Y={y:.3f}, Z={z:.3f}")
            motors_ok = all(m.get('enabled', False) for m in motors)
            self.lbl_motors.setText(f"Моторы: {'✓' if motors_ok else '⚠'}")
        except Exception as e:
            self.log(f"📡 Ошибка статуса: {e}")

    # === Видео (Модуль В) ===
    @pyqtSlot()
    def update_video(self):
        if not self.cameras.is_open:
            return
        try:
            frame1, frame2 = self.cameras.read()
            if frame1 is not None:
                self._set_pixmap(self.vision_display1, frame1)
            if frame2 is not None:
                self._set_pixmap(self.vision_display2, frame2)
            # Здесь — обработка (детекция контуров, цвета и т.д.)
            # self._set_pixmap(self.vision_display3, processed_frame)
        except:
            pass

    def _set_pixmap(self, label, frame):
        from PyQt5.QtGui import QImage, QPixmap
        h, w, ch = frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        label.setPixmap(QPixmap.fromImage(qt_image).scaled(
            label.width(), label.height(), Qt.KeepAspectRatio))

    # === Логи ===
    def log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self.logger.log(f"[{ts}] {msg}")

    @pyqtSlot(str)
    def append_log(self, line):
        self.log_view.append(line)
        self.log_view.verticalScrollBar().setValue(self.log_view.verticalScrollBar().maximum())

    @pyqtSlot()
    def save_log(self):
        try:
            path = self.logger.save_to_file()
            self.log(f"💾 Лог сохранён: {os.path.basename(path)}")
            QMessageBox.information(self, "Успех", f"Лог: {path}")
        except Exception as e:
            self.log(f"❌ Ошибка: {e}")

    def closeEvent(self, event):
        self.status_timer.stop()
        self.video_timer.stop()
        self.api.disconnect()
        self.cameras.release()
        self.logger.close()
        event.accept()