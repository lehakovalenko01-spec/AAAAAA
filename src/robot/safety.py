# src/robot/safety.py
"""
Модуль безопасности роботизированной системы
"""

class SafetyMonitor:
    """Монитор безопасности роботизированной ячейки"""
    
    def __init__(self):
        self.emergency_stop = False
        self.zone_violation = False
        self.over_temperature = False
        self.collision_detected = False
        self.safety_zones = {
            'x_min': -0.5, 'x_max': 0.5,
            'y_min': -0.5, 'y_max': 0.5,
            'z_min': 0.1, 'z_max': 0.7
        }
        
    def check_position(self, position):
        """Проверка позиции на выход за пределы рабочей зоны"""
        if len(position) >= 3:
            x, y, z = position[0], position[1], position[2]
            
            if not (self.safety_zones['x_min'] <= x <= self.safety_zones['x_max']):
                self.zone_violation = True
                return False, "Нарушение границы по оси X"
                
            if not (self.safety_zones['y_min'] <= y <= self.safety_zones['y_max']):
                self.zone_violation = True
                return False, "Нарушение границы по оси Y"
                
            if not (self.safety_zones['z_min'] <= z <= self.safety_zones['z_max']):
                self.zone_violation = True
                return False, "Нарушение границы по оси Z"
                
        self.zone_violation = False
        return True, "Позиция в пределах безопасной зоны"
        
    def check_temperature(self, temperatures):
        """Проверка температуры двигателей"""
        if temperatures:
            max_temp = max(temperatures)
            if max_temp > 70:
                self.over_temperature = True
                return False, f"Критическая температура: {max_temp:.1f}°C"
            elif max_temp > 60:
                return True, f"Высокая температура: {max_temp:.1f}°C (предупреждение)"
                
        self.over_temperature = False
        return True, "Температура в норме"
        
    def check_emergency(self):
        """Проверка состояния аварийной остановки"""
        return self.emergency_stop
        
    def set_emergency_stop(self, state):
        """Установка состояния аварийной остановки"""
        self.emergency_stop = state
        return self.emergency_stop
        
    def reset_safety(self):
        """Сброс всех флагов безопасности"""
        self.emergency_stop = False
        self.zone_violation = False
        self.over_temperature = False
        self.collision_detected = False
        return True
        
    def get_safety_status(self):
        """Получение статуса безопасности"""
        return {
            'emergency_stop': self.emergency_stop,
            'zone_violation': self.zone_violation,
            'over_temperature': self.over_temperature,
            'collision_detected': self.collision_detected,
            'all_ok': not (self.emergency_stop or self.zone_violation or 
                          self.over_temperature or self.collision_detected)
        }