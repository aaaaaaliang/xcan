import time
from core.bus import EventBus
from core.can_sim import CANSimulator

class XCAN:
    def __init__(self):
        self.bus = EventBus()
        self.sim = CANSimulator(self.bus)

    def start(self):
        self.sim.start()

    def stop(self):
        self.sim.stop()

    def set_can_id(self, can_id: int):
        self.sim.set_can_id(can_id)

    def set_period(self, period: float):
        self.sim.set_period(period)

    def wait(self, seconds: float):
        time.sleep(seconds)
