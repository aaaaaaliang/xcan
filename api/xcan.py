from core.bus.bus import EventBus
from core.adapters.python_can import PythonCanAdapter


class XCAN:
    def __init__(self):
        self.event_bus = EventBus()
        self.adapter = PythonCanAdapter(self.event_bus)

    def start(self):
        self.adapter.start()

    def stop(self):
        self.adapter.stop()

    def subscribe(self, handler):
        self.event_bus.subscribe(handler)

    def send_test_frame(self, can_id: int = 0x123):
        # 发一条固定测试帧（前端能看到）
        self.adapter.send(can_id, [1, 2, 3, 4, 5, 6, 7, 8])
