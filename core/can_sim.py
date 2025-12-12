import time
import random
import threading
from core.event import CANFrameEvent

class CANSimulator:
    def __init__(self, bus):
        self.bus = bus
        self.can_id = 0x100
        self.period = 0.5
        self._running = False
        self._thread = None

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def set_can_id(self, can_id: int):
        self.can_id = can_id

    def set_period(self, period: float):
        self.period = period

    def _loop(self):
        while self._running:
            evt = CANFrameEvent(
                ts=time.time(),
                can_id=self.can_id,
                data=[random.randint(0, 255) for _ in range(8)],
                channel=0
            )
            self.bus.publish(evt)
            time.sleep(self.period)
