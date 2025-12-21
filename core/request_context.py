"""core.request_context

RequestContext 描述"一次请求"的生命周期。

Stage 1 定版目标：
- expect_id -> match_fn
- 仍然只关心"一次请求如何等待"，不解析任何协议
- 默认只捕获第一条命中的 RX 作为 response

设计约束：
- RequestContext 不依赖 FastAPI/UI/UDS/isotp
- 只处理 CANFrameEvent（系统统一帧事件）
"""

from __future__ import annotations

import time
import threading
from dataclasses import dataclass
from typing import Callable, Optional

from core.event.can_frame import CANFrameEvent


MatchFn = Callable[[CANFrameEvent], bool]


@dataclass
class RequestResult:
    """一次请求的结果。"""

    ok: bool
    response: Optional[CANFrameEvent]
    error: Optional[str] = None


class RequestContext:
    """一次请求上下文。

    参数：
    - match_fn: 判断某条 RX 是否命中的函数
    - timeout: 超时时间（秒）

    行为：
    - on_rx(evt): 如果命中，保存 response 并唤醒 wait()
    - wait(): 阻塞等待直到命中或超时

    注意：
    - V1/V1.1 仍为"单响应"：只取第一条命中响应
    - 后续 Stage 3（ISO-TP）可扩展为 payload 级别匹配
    """

    def __init__(self, match_fn: MatchFn, timeout: float) -> None:
        self.match_fn = match_fn
        self.timeout = float(timeout)

        self.start_ts = time.time()
        self._done = threading.Event()
        self._lock = threading.Lock()

        self.response: Optional[CANFrameEvent] = None
        self._finished: bool = False

    def on_rx(self, evt: CANFrameEvent) -> None:
        """由 CanClient 在收到 RX 时分发调用。"""
        # 只关心 RX
        if evt.direction != "rx":
            return

        with self._lock:
            if self._finished:
                return

            if self.match_fn(evt):
                self.response = evt
                self._finished = True
                self._done.set()

    def wait(self) -> RequestResult:
        """同步等待请求完成。"""
        remaining = self.timeout - (time.time() - self.start_ts)
        if remaining <= 0:
            with self._lock:
                self._finished = True
            return RequestResult(ok=False, response=None, error="timeout")

        ok = self._done.wait(timeout=remaining)
        if not ok:
            with self._lock:
                self._finished = True
            return RequestResult(ok=False, response=None, error="timeout")

        return RequestResult(ok=True, response=self.response)

    def finish(self) -> None:
        """强制结束上下文（例如被外部移除/取消）。"""
        with self._lock:
            self._finished = True
            self._done.set()

    def is_finished(self) -> bool:
        with self._lock:
            return self._finished
