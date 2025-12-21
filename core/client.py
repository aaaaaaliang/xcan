from core.request_context import RequestContext

class CanClient:
    def __init__(self,xc):
        self.xc = xc
        self._current_ctx = None
        self.xc.subscribe(self._on_event)

    def _on_event(self, evt):
        # 只把 RX 交给当前上下文
        if self._current_ctx and evt.direction == "rx":
            self._current_ctx.on_rx(evt)
    
    def send_and_wait(self, can_id, data, expect_id, timeout=1.0):
            # 创建请求上下文
            ctx = RequestContext(expect_id=expect_id, timeout=timeout)
            self._current_ctx = ctx

            try:
                # 发送请求
                self.xc.adapter.send(can_id, data)
                # 等待响应
                resp = ctx.wait()
                return resp
            finally:
                # 清理上下文（非常重要）
                self._current_ctx = None