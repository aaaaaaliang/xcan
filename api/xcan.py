from core.bus.bus import EventBus
from core.adapters.python_can import PythonCanAdapter
import threading
import time

class XCAN:
    def __init__(self):
        # 抽象的event层(存handler)
        self.event_bus = EventBus()
        # pythoncan适配层(存bus)
        self.adapter = PythonCanAdapter(self.event_bus)
        
        # 周期线程
        self._period_thread = None
        self._period_running = False
        self._period = 0.0
    
    # 启动can适配器
    def start(self):
        self.adapter.start()

    def stop(self):
        self.adapter.stop()
        self._stop_period_thread()

    def subscribe(self, handler):
        # 添加handler
        self.event_bus.subscribe(handler)

    def send_test_frame(self, can_id: int = 0x123):
        # 发一条固定测试帧（前端能看到）
        self.adapter.send(can_id, [1, 2, 3, 4, 5, 6, 7, 8])

    def send(self, can_id: int, data: list[int], extended: bool = False):
        self.adapter.send(can_id, data, extended)

    def set_period(self, period: float):
        self._stop_period_thread()
        if period <= 0:
            return
        
        self._period = period
        self._period_running = True
        self._period_thread = threading.Thread(target=self._period_loop, daemon=True)
        self._period_thread.start()

    def _stop_period_thread(self):
        self._period_running = False
        if self._period_thread and self._period_thread.is_alive():
            self._period_thread.join(timeout=0.2)

    # 发送测试帧
    def _period_loop(self):
        while self._period_running:
            self.send_test_frame(0x123)
            time.sleep(self._period)
