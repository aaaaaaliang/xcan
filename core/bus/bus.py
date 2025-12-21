"""core.bus.bus

EventBus 是系统的"事实广播"层：
- 只负责把事件广播给订阅者
- 绝不做过滤、匹配、业务判断
- 绝不保存业务状态

Stage 1 目标：让 EventBus 稳定且可长期不改。
"""

from __future__ import annotations

import threading
from typing import Callable, List, Any


class EventBus:
    def __init__(self) -> None:
        self._subscribers: List[Callable[[Any], None]] = []
        self._lock = threading.Lock()

    def subscribe(self, handler: Callable[[Any], None]) -> None:
        """订阅事件。

        注意：EventBus 不做 handler 去重，也不做异常吞掉；
        handler 自己保证健壮（或在上层统一包一层）。
        """
        with self._lock:
            self._subscribers.append(handler)

    def publish(self, event: Any) -> None:
        """发布事件到所有订阅者。"""
        with self._lock:
            subscribers = list(self._subscribers)

        # 逐个调用，保持简单透明（无业务逻辑）
        for handler in subscribers:
            handler(event)
