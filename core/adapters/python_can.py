import threading
import time
import can

from core.event.can_frame import CANFrameEvent


# 解耦
class PythonCanAdapter:
    """
    python-can 适配器：在家无硬件时使用 virtual 总线。
    receive_own_messages=True 让自己发的消息也能自己收到，便于验证整条链路。
    """
    def __init__(self, event_bus):
        # 抽象的can数据层 用来增加功能
        self.event_bus = event_bus
        # 封装的python-can对象
        self.bus = can.Bus(
            interface="virtual",
            channel=0,
            receive_own_messages=True,
        )
        self._running = False
        self._thread = None


    def start(self):
        if self._running:
            print("can adapter is already running")
            return
        self._running = True
        self._thread = threading.Thread(target=self._rx_loop, daemon=True) 
        self._thread.start()

    def stop(self):
        # 通知线程停止
        self._running = False

    def send(self, can_id: int, data: list[int], extended: bool = False):
        msg = can.Message(
            arbitration_id=can_id,
            data=bytearray(data),
            is_extended_id=extended
        )
        self.bus.send(msg)

        # 也发布一条 tx 事件（方便 UI/日志区分）
        self.event_bus.publish(CANFrameEvent(
            ts=time.time(),
            can_id=can_id,
            data=list(data),
            is_extended_id=extended,
            direction="tx"
        ))

    def _rx_loop(self):
        while self._running:
            msg = self.bus.recv(timeout=1)
            if msg is None:
                continue

            evt = CANFrameEvent(
                # getattr 安全取值
                ts=getattr(msg, "timestamp", time.time()),
                can_id=msg.arbitration_id,
                data=list(msg.data),
                is_extended_id=msg.is_extended_id,
                direction="rx"
            )
            self.event_bus.publish(evt)
