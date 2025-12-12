from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import time
from backend.deps import xc, can_buffer



from backend.deps import xc, can_buffer

app = FastAPI(title="XCAN Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== REST API（控制）=====
@app.post("/start")
def start():
    xc.start()
    return {"ok": True}

@app.post("/stop")
def stop():
    xc.stop()
    return {"ok": True}

@app.post("/period/{value}")
def set_period(value: float):
    xc.set_period(value)
    return {"ok": True}

# # ===== WebSocket（状态 + CAN Trace）=====
# @app.websocket("/ws/status")
# async def ws_status(ws: WebSocket):
#     await ws.accept()
#     try:
#         while True:
#             await ws.send_json({
#                 "ts": time.time(),
#                 "running": xc.sim._running,
#                 "can_id": xc.sim.can_id,
#                 "period": xc.sim.period,
#                 "can_frames": list(can_buffer),  # ✅ 前端要的字段
#             })
#             await asyncio.sleep(0.3)
#     except WebSocketDisconnect:
#         print("WS disconnected")
#     except Exception as e:
#         print("WS error:", e)


@app.websocket("/ws/status")
async def ws_status(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            await ws.send_json({
                "ts": time.time(),
                "running": xc.sim._running,
                "can_id": xc.sim.can_id,
                "period": xc.sim.period,
                "can_frames": list(can_buffer),  # ✅ 关键在这
            })
            await asyncio.sleep(0.3)
    except WebSocketDisconnect:
        pass
