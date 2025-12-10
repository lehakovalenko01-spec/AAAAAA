# src/logger/system_logger.py
import os
from datetime import datetime

class SystemLogger:
    def __init__(self):
        self.logs = []
        self.callback = None
        os.makedirs("logs", exist_ok=True)

    def set_gui_callback(self, cb):
        self.callback = cb

    def log(self, msg):
        self.logs.append(msg)
        if self.callback:
            self.callback(msg)

    def save_to_file(self):
        name = f"module_log_{datetime.now():%Y%m%d_%H%M%S}.log"
        path = os.path.join("logs", name)
        with open(path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.logs))
        return path

    def close(self): pass