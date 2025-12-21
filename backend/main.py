import asyncio
import time
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from backend.deps import client

from backend.deps import xc, can_buffer

app = FastAPI(title="XCAN Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    xc.send_test_frame()
    return {"ok": True}

@app.post("/send_and_wait")
def send_and_wait():
    resp = client.send_and_wait(
        can_id=0x123,
        data=[1,2,3,4,5,6,7,8],
        expect_id=0x101,
        timeout=1.0
    )
    if resp is None:
        return {"ok": False, "error": "timeout"}
    return {
        "ok": True,
        "resp": {
            "can_id": resp.can_id,
            "data": resp.data
        }
    }

@app.websocket("/ws/status")
async def ws_status(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            await ws.send_json({
                "ts": time.time(),
                "running": True,
                "can_frames": list(can_buffer),
            })
            await asyncio.sleep(0.2)
    except WebSocketDisconnect:
        return

def main():
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)

if __name__ == "__main__":
    main()
