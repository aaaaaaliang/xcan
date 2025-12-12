from api.xcan import XCAN

xc = XCAN()

print("Start CAN sim")
xc.start()

xc.set_period(0.5)
xc.wait(2)

print("Speed up")
xc.set_period(0.1)
xc.wait(2)

print("Change CAN ID")
xc.set_can_id(0x200)
xc.wait(2)

print("Stop")
xc.stop()
