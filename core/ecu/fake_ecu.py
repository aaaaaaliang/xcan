from core.event.can_frame import CANFrameEvent


class FakeECU:
    """
    一个最简单的假 ECU：
    - 监听 RX
    - 收到指定 ID，就回一条固定响应
    """

    def __init__(self, adapter):
        self.adapter = adapter

    def on_can_event(self, evt: CANFrameEvent):
        # 只关心 RX
        if evt.direction != "rx":
            return

        # 如果收到 0x100，就回 0x101
        if evt.can_id == 0x123:
            # 构造一个“响应”
            resp_id = 0x101
            resp_data = [0x02, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]

            self.adapter.send(resp_id, resp_data)
