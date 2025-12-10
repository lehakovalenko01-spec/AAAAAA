# src/robot/api_client.py
try:
    from motion_core import RobotClient
    _HAS_API = True
except ImportError:
    _HAS_API = False
    RobotClient = None


class MotionCoreAPI:
    def __init__(self):
        self.client = None
        self.is_connected = False

    def connect(self):
        if _HAS_API:
            try:
                self.client = RobotClient(host="127.0.0.1", port=5000)
                self.client.connect()
                self.is_connected = True
                return True
            except:
                pass
        # Симуляция
        self.is_connected = True
        return True

    def disconnect(self): self.is_connected = False

    def start(self): pass
    def stop(self): pass
    def pause(self): pass
    def resume(self): pass

    def move_to_home(self):
        if _HAS_API and self.client:
            self.client.movej([0, -1.57, 1.57, -1.57, -1.57, 0], vel=0.5)

    def gripper_open(self):
        if _HAS_API and self.client and hasattr(self.client, 'gripper'):
            self.client.gripper.control(0)

    def gripper_close(self):
        if _HAS_API and self.client and hasattr(self.client, 'gripper'):
            self.client.gripper.control(100)

    def get_robot_status(self): return "Готов" if self.is_connected else "Отключён"
    def get_tcp_pose(self): return [0.3, 0.0, 0.4] if self.is_connected else None
    def get_motor_states(self): return [{'enabled': True} for _ in range(6)]