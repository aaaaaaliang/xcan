"""backend.main

FastAPI 后端入口：
- 提供 HTTP 控制接口
- 提供 WebSocket 实时 Trace

Stage 1 定版目标：
- 所有"主动发送"统一走 CanClient（系统唯一请求入口）
- send_and_wait 仍保留 expect_id 参数，对外 API 稳定；内部使用 match_fn

启动方式（二选一）：
1) python -m backend.main
2) uvicorn backend.main:app --reload
"""

from __future__ import annotations

import asyncio
import time
from typing import List

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.deps import xc, can_buffer, client

app = FastAPI(title="XCAN Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SendRequest(BaseModel):
    can_id: int
    data: List[int]
    extended: bool = False


class SendWaitRequest(BaseModel):
    can_id: int
    data: List[int]
    expect_id: int
    timeout: float = 1.0
    extended: bool = False


@app.post("/start")
def start():
    xc.start()
    return {"ok": True}


@app.post("/stop")
def stop():
    xc.stop()
    return {"ok": True}


@app.post("/send_test")
def send_test():
    # Stage 1：主动发送统一走 client
    client.send(0x123, [1, 2, 3, 4, 5, 6, 7, 8], extended=False)
    return {"ok": True}


@app.post("/send")
def send(req: SendRequest):
    # Stage 1：主动发送统一走 client
    client.send(req.can_id, req.data, extended=req.extended)
    return {"ok": True}


@app.post("/send_and_wait")
def send_and_wait(req: SendWaitRequest):
    result = client.send_and_wait_expect_id(
        can_id=req.can_id,
        data=req.data,
        expect_id=req.expect_id,
        timeout=req.timeout,
        extended=req.extended,
    )

    if not result.ok or result.response is None:
        return {"ok": False, "error": result.error or "timeout"}

    resp = result.response
    return {
        "ok": True,
        "resp": {
            "can_id": resp.can_id,
            "data": resp.data,
            "is_extended_id": resp.is_extended_id,
            "ts": resp.ts,
        },
    }


@app.post("/period/{value}")
def set_period(value: float):
    # 周期发送属于 XCAN 的设备控制能力，保留在 xc
    xc.set_period(value)
    return {"ok": True}


@app.websocket("/ws/status")
async def ws_status(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            data = {
                "ts": time.time(),
                "running": True,
                "can_frames": list(can_buffer),
            }
            await ws.send_json(data)
            await asyncio.sleep(0.2)
    except WebSocketDisconnect:
        return
    except Exception:
        return


def main():
    import uvicorn

    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
