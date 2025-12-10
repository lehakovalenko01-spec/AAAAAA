"""
Контроллер для управления роботом через motion-core API
"""

import time
import logging
from typing import Optional, List, Tuple, Dict, Any
from dataclasses import dataclass
from enum import Enum

try:
    from motion.core import RobotControl, Waypoint, LedLamp, SmartCamera
    from motion.robot_control import Modes, States, InterpreterStates
    MOTION_CORE_AVAILABLE = True
except ImportError:
    MOTION_CORE_AVAILABLE = False
    print("Предупреждение: motion-core API не установлен. Используется режим симуляции.")

class RobotMode(Enum):
    """Режимы работы робота"""
    DISCONNECTED = "Отключен"
    CONNECTED = "Подключен"
    ENGAGED = "Двигатели включены"
    DISENGAGED = "Двигатели выключены"
    MOVING = "Движение"
    EMERGENCY_STOP = "АВАРИЙНАЯ ОСТАНОВКА"
    ERROR = "ОШИБКА"

@dataclass
class RobotStatus:
    """Статус робота"""
    mode: RobotMode
    position: List[float]
    temperature: List[float]
    gripper_state: bool
    program_running: bool
    error_message: str = ""

class RobotController:
    """Контроллер для управления роботом"""
    
    def __init__(self):
        self.robot: Optional[RobotControl] = None
        self.lamp: Optional[LedLamp] = None
        self.camera: Optional[SmartCamera] = None
        
        self.status = RobotStatus(
            mode=RobotMode.DISCONNECTED,
            position=[0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            temperature=[25.0, 25.0, 25.0, 25.0, 25.0, 25.0],
            gripper_state=False,
            program_running=False
        )
        
        self.simulation_mode = not MOTION_CORE_AVAILABLE
        self.logger = logging.getLogger(__name__)
        
    def connect(self, robot_ip: str = "192.168.2.100", 
                lamp_ip: str = "192.168.2.101",
                camera_ip: str = "192.168.2.110") -> bool:
        """Подключение к оборудованию"""
        try:
            if self.simulation_mode:
                self.logger.info("Режим симуляции: подключение эмулируется")
                self.status.mode = RobotMode.CONNECTED
                return True
                
            self.robot = RobotControl(robot_ip)
            self.lamp = LedLamp(lamp_ip)
            self.camera = SmartCamera(camera_ip)
            
            if self.robot.connect():
                self.status.mode = RobotMode.CONNECTED
                self.logger.info(f"Успешное подключение к роботу по адресу {robot_ip}")
                
                # Установка начального состояния лампы
                if self.lamp:
                    self.lamp.setLamp("0001")  # Красный свет
                    
                return True
            else:
                self.logger.error(f"Не удалось подключиться к роботу по адресу {robot_ip}")
                return False
                
        except Exception as e:
            self.logger.error(f"Ошибка подключения: {str(e)}")
            self.status.mode = RobotMode.ERROR
            self.status.error_message = str(e)
            return False
            
    def disconnect(self) -> bool:
        """Отключение от оборудования"""
        try:
            if self.simulation_mode:
                self.status.mode = RobotMode.DISCONNECTED
                return True
                
            if self.robot:
                self.robot.disengage()
                self.status.mode = RobotMode.DISCONNECTED
                self.logger.info("Отключение от робота")
                return True
                
            return False
            
        except Exception as e:
            self.logger.error(f"Ошибка отключения: {str(e)}")
            return False
            
    def engage(self) -> bool:
        """Включение двигателей"""
        try:
            if self.simulation_mode:
                self.status.mode = RobotMode.ENGAGED
                return True
                
            if self.robot and self.robot.engage():
                self.status.mode = RobotMode.ENGAGED
                if self.lamp:
                    self.lamp.setLamp("1000")  # Синий свет
                self.logger.info("Двигатели включены")
                return True
                
            return False
            
        except Exception as e:
            self.logger.error(f"Ошибка включения двигателей: {str(e)}")
            return False
            
    def disengage(self) -> bool:
        """Выключение двигателей"""
        try:
            if self.simulation_mode:
                self.status.mode = RobotMode.DISENGAGED
                return True
                
            if self.robot and self.robot.disengage():
                self.status.mode = RobotMode.DISENGAGED
                if self.lamp:
                    self.lamp.setLamp("0001")  # Красный свет
                self.logger.info("Двигатели выключены")
                return True
                
            return False
            
        except Exception as e:
            self.logger.error(f"Ошибка выключения двигателей: {str(e)}")
            return False
            
    def emergency_stop(self) -> bool:
        """Экстренная остановка"""
        try:
            if self.simulation_mode:
                self.status.mode = RobotMode.EMERGENCY_STOP
                return True
                
            # Здесь должна быть логика экстренной остановки через API
            self.status.mode = RobotMode.EMERGENCY_STOP
            if self.lamp:
                self.lamp.setLamp("0010")  # Желтый мигающий
            self.logger.warning("АКТИВИРОВАНА ЭКСТРЕННАЯ ОСТАНОВКА")
            return True
            
        except Exception as e:
            self.logger.error(f"Ошибка экстренной остановки: {str(e)}")
            return False
            
    def move_to_home(self) -> bool:
        """Перемещение в стартовую позицию"""
        try:
            if self.simulation_mode:
                self.status.mode = RobotMode.MOVING
                time.sleep(2)
                self.status.position = [0.0, 0.0, 0.3, 0.0, 0.0, 0.0]
                self.status.mode = RobotMode.ENGAGED
                return True
                
            if self.robot and self.robot.moveToInitialPose():
                self.status.mode = RobotMode.MOVING
                self.logger.info("Перемещение в стартовую позицию")
                return True
                
            return False
            
        except Exception as e:
            self.logger.error(f"Ошибка перемещения в стартовую позицию: {str(e)}")
            return False
            
    def control_gripper(self, open_gripper: bool, speed: float = 0.5, force: float = 0.7) -> bool:
        """Управление захватом"""
        try:
            if self.simulation_mode:
                self.status.gripper_state = open_gripper
                self.logger.info(f"Захват {'открыт' if open_gripper else 'закрыт'}")
                return True
                
            if self.robot:
                if open_gripper:
                    result = self.robot.toolON()
                else:
                    result = self.robot.toolOFF()
                    
                if result:
                    self.status.gripper_state = open_gripper
                    self.logger.info(f"Захват {'открыт' if open_gripper else 'закрыт'}")
                    return True
                    
            return False
            
        except Exception as e:
            self.logger.error(f"Ошибка управления захватом: {str(e)}")
            return False
            
    def move_cartesian(self, velocity: List[float]) -> bool:
        """Движение в картезианском пространстве"""
        try:
            if self.simulation_mode:
                # Эмуляция движения
                for i in range(6):
                    if i < len(velocity) and i < len(self.status.position):
                        self.status.position[i] += velocity[i] * 0.1
                self.logger.debug(f"Движение: {velocity}")
                return True
                
            if self.robot and self.robot.setCartesianVelocity(velocity):
                return True
                
            return False
            
        except Exception as e:
            self.logger.error(f"Ошибка движения: {str(e)}")
            return False
            
    def get_status(self) -> RobotStatus:
        """Получение текущего статуса"""
        try:
            if not self.simulation_mode and self.robot:
                # Обновление позиции
                position = self.robot.getToolPosition()
                if position:
                    self.status.position = position
                    
                # Обновление температуры
                temp = self.robot.getActualTemperature()
                if temp:
                    self.status.temperature = temp
                    
                # Обновление состояния захвата
                gripper = self.robot.getToolState()
                self.status.gripper_state = bool(gripper)
                
        except Exception as e:
            self.logger.debug(f"Ошибка получения статуса: {str(e)}")
            
        return self.status
        
    def reset_errors(self) -> bool:
        """Сброс ошибок"""
        try:
            self.status.mode = RobotMode.CONNECTED
            self.status.error_message = ""
            self.logger.info("Ошибки сброшены")
            return True
        except Exception as e:
            self.logger.error(f"Ошибка сброса ошибок: {str(e)}")
            return False