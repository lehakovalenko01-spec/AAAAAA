# src/robot/safety.py
class SafetyMonitor:
    def __init__(self, api):
        self.api = api

    def trigger_emergency_stop(self):
        self.api.stop()
        # В реальности: self.api.client.set_digital_out(1, True)

    def reset_fault(self):
        return True  # в симуляции — всегда успешно