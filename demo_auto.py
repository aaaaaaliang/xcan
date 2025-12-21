"""demo_auto.py

一个最小的后端自测脚本：
- 启动 XCAN
- 周期发送测试帧
- 观察控制台/前端 trace

运行：
python demo_auto.py
"""

import time
from api.xcan import XCAN


def main():
    xc = XCAN()

    print("Start CAN sim")
    xc.start()

    print("Period send: 0.5s")
    xc.set_period(0.5)
    time.sleep(2)

    print("Speed up: 0.1s")
    xc.set_period(0.1)
    time.sleep(2)

    print("Stop periodic")
    xc.set_period(0)

    print("Stop")
    xc.stop()


if __name__ == "__main__":
    main()
