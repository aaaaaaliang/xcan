import time
import threading

class RequestContext:
    def __init__(self, expect_id: int, timeout: float):
     self.expect_id = expect_id
     self.timeout = timeout
     self._done = threading.Event()
     self.start_ts = time.time()
     self.response = None


    def on_rex(self,evt):
        if evt.can_id == self.expect_id:
            self.response = evt
            self._done.set()
    
    def wait(self):
        remaining = self.timeout - (time.time() - self.start_ts)
        if remaining <=0:
           return None
    
        ok = self._done.wait(timeout=remaining)
        return self.response if ok else None