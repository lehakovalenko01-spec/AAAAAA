"""
Константы приложения
"""

# Цвета для GUI
COLORS = {
    'primary': '#2196F3',
    'success': '#4CAF50',
    'danger': '#f44336',
    'warning': '#ff9800',
    'info': '#00bcd4',
    'dark': '#333333',
    'light': '#f5f5f5'
}

# Размеры окон
WINDOW_SIZE = {
    'width': 1400,
    'height': 800
}

# IP-адреса по умолчанию
DEFAULT_IPS = {
    'robot': '192.168.2.100',
    'lamp': '192.168.2.101',
    'camera': '192.168.2.110'
}

# Пределы безопасности
SAFETY_LIMITS = {
    'position_x': {'min': -0.5, 'max': 0.5},
    'position_y': {'min': -0.5, 'max': 0.5},
    'position_z': {'min': 0.1, 'max': 0.7},
    'temperature': {'warning': 60, 'critical': 70},
    'velocity': {'max': 0.05}
}

# Тексты интерфейса
TEXTS = {
    'app_title': 'Управление роботизированной ячейкой - ЧВТ 2025',
    'connection': 'Подключение к оборудованию',
    'control': 'Основное управление',
    'manual': 'Ручное управление',
    'visualization': 'Визуализация состояния',
    'logs': 'Логи системы'
}