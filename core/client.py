"""core.client

CanClient 是系统"主动请求"的唯一入口（系统核心之一）。

Stage 1 定版目标：
1) 支持多个 RequestContext 同时处于等待态（contexts 列表）
2) 请求匹配由 RequestContext.match_fn 决定（而不是 expect_id）
3) CanClient 仍然不解析协议（不区分 UDS/普通 CAN）

约束：
- 线程安全：RX 线程会持续调用 _on_event
- contexts 的增删需要 lock
"""

from __future__ import annotations

import time
import threading
from typing import Callable, List, Optional

from core.request_context import RequestContext, RequestResult, MatchFn


class CanClient:
    def __init__(self, xc) -> None:
        self.xc = xc

        # Stage 1：支持多个等待态上下文（不是并发发送，而是并存等待）
        self._contexts: List[RequestContext] = []
        self._lock = threading.Lock()

        # 订阅事件总线（RX/TX 都会进来，这里只处理 RX）
        self.xc.subscribe(self._on_event)

    def _on_event(self, evt) -> None:
        """事件总线回调。把 RX 广播给所有 contexts。"""
        if evt.direction != "rx":
            return

        with self._lock:
            # 复制一份，避免回调中 contexts 变化导致迭代异常
            contexts = list(self._contexts)

        for ctx in contexts:
            ctx.on_rx(evt)

        # 清理已完成的上下文（避免列表长期增长）
        self._cleanup_finished()

    def _cleanup_finished(self) -> None:
        with self._lock:
            if not self._contexts:
                return
            self._contexts = [c for c in self._contexts if not c.is_finished()]

    def _register(self, ctx: RequestContext) -> None:
        with self._lock:
            self._contexts.append(ctx)

    def _unregister(self, ctx: RequestContext) -> None:
        with self._lock:
            if ctx in self._contexts:
                self._contexts.remove(ctx)
        ctx.finish()

    # -------------------- 对外 API --------------------

    def ensure_started(self) -> None:
        """确保 adapter 的 RX 线程启动。"""
        self.xc.adapter.start()

    def send(self, can_id: int, data: list[int], extended: bool = False) -> None:
        """仅发送，不等待响应。FastAPI 所有主动发送都应走这里。"""
        self.ensure_started()
        # 给 RX 线程一点时间进入 recv（virtual 总线时会更稳定）
        time.sleep(0.01)
        self.xc.adapter.send(can_id, data, extended)

    def send_and_wait(
        self,
        can_id: int,
        data: list[int],
        match_fn: MatchFn,
        timeout: float = 1.0,
        extended: bool = False,
    ) -> RequestResult:
        """发送并等待匹配到的 RX。

        注意：
        - match_fn 只决定"哪些 RX 算我的响应"
        - 具体协议（UDS/ISO-TP）不在这里处理
        """
        ctx = RequestContext(match_fn=match_fn, timeout=timeout)
        self._register(ctx)

        try:
            self.ensure_started()
            time.sleep(0.01)
            self.xc.adapter.send(can_id, data, extended)
            return ctx.wait()
        finally:
            # 不论成功/失败，都移除 ctx（Stage 1：一次请求即结束）
            self._unregister(ctx)

    def send_and_wait_expect_id(
        self,
        can_id: int,
        data: list[int],
        expect_id: int,
        timeout: float = 1.0,
        extended: bool = False,
    ) -> RequestResult:
        """为了保持 Stage 0 旧 API 兼容：expect_id -> match_fn。

        Stage 1 定版后，FastAPI 可以继续用 expect_id 参数，
        内部统一走 match_fn。
        """

        def _match(evt) -> bool:
            return evt.can_id == expect_id

        return self.send_and_wait(
            can_id=can_id,
            data=data,
            match_fn=_match,
            timeout=timeout,
            extended=extended,
        )
