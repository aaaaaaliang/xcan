from collections import deque
from api.xcan import XCAN
from core.ecu.fake_ecu import FakeECU
from core.client import CanClient

# 全局唯一实例
xc = XCAN()

# 环形缓冲区：保存最近 200 条 CAN
CAN_BUFFER_SIZE = 200
# 双端队列
can_buffer = deque(maxlen=CAN_BUFFER_SIZE)
fake_ecu = FakeECU(xc.adapter)

def on_can_event(evt):
    can_buffer.append({
        "ts": evt.ts,
        "can_id": evt.can_id,
        "data": evt.data,
        "is_extended_id": evt.is_extended_id,
        "direction": evt.direction,
    })

# 订阅事件总线
xc.subscribe(on_can_event)
xc.subscribe(fake_ecu.on_can_event)
client = CanClient(xc)
