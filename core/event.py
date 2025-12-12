from dataclasses import dataclass
from typing import Literal

@dataclass
class CANFrameEvent:
    ts: float
    can_id: int
    data: list[int]
    channel: int = 0

    # CAN ID type
    is_extended_id: bool = False

    # Direction
    direction: Literal["rx", "tx"] = "rx"

    # CAN FD
    is_fd: bool = False
    brs: bool = False
    esi: bool = False
