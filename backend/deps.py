from api.xcan import XCAN
from collections import deque

# ===== 全局唯一实例 =====
xc = XCAN()

# ===== CAN 环形缓冲区 =====
CAN_BUFFER_SIZE = 50
can_buffer = deque(maxlen=CAN_BUFFER_SIZE)

# ===== CAN 回调 =====
def on_can_event(event):
    can_buffer.append({
        "can_id": event.can_id,
        "data": event.data
    })

# ===== 订阅 CAN 总线 =====
xc.bus.subscribe(on_can_event)
