CAN Frame
   ↓
Simulator
   ↓
Bus / Event
   ↓
State

python -m backend.main
uvicorn backend.main:app --reload
