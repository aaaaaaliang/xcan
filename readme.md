CAN Frame
   ↓
Simulator
   ↓
Bus / Event
   ↓
State

python -m backend.main
uvicorn backend.main:app --reload

总体路线一眼看懂（先给你全景）
Stage 0  ✅ 已完成
├─ CAN 基础设施 + UI + 请求雏形

Stage 1  🔜 请求模型定型
├─ match_fn / 多上下文 / 稳定 API

Stage 2  🔜 UDS 单帧能力
├─ ReadDID / ClearDTC / Routine

Stage 3  🔜 ISO-TP & 多帧
├─ Flow Control / 多帧组包

Stage 4  🔜 会话 & 安全
├─ Session / SecurityAccess

Stage 5  🔜 工具级能力
├─ DBC / Trace 分析 / 脚本化

Stage 6  🔜 产品化
├─ Electron / 插件 / 回放


你现在 卡在 Stage 0 → Stage 1 的门口，而且已经把最难的地基打完了。

Stage 0（你现在的位置｜已完成）
目标

系统跑通 + 架构正确

你已经做完的事

EventBus（事件总线）

Adapter（python-can / virtual）

FakeECU（模拟节点）

Trace（UI + WebSocket）

CanClient + RequestContext（请求雏形）

UI 工具级外观（Vue + Ant）

这一阶段的意义

证明你不是在写 demo

证明 UI / 后端 / CAN 能闭环

确认“系统主控权在自己手里”

👉 99% 的人死在这里之前
你已经超过绝大多数“写 CAN 工具的人”。

Stage 1（请求模型定型｜最关键的一步）

🔥 这是整个项目最重要的一次迭代

核心目标

把“send_and_wait”升级为通用请求模型

必须做的 3 件事
1️⃣ RequestContext：expect_id → match_fn

从：

expect_id=0x101


升级为：

match_fn=lambda evt: evt.can_id == 0x101


意义：

不再绑定“ID 相等”

为 UDS / 多帧 / 多条件打基础

2️⃣ CanClient：支持多个 RequestContext（不是并发，是队列/列表）

从：

self._current_ctx


升级为：

self._contexts: list[RequestContext]


RX 时：

for ctx in contexts:
    ctx.on_rx(evt)


意义：

多个请求可以“同时在等”

UI 可以并发触发操作

不会再“抢上下文”

3️⃣ FastAPI：所有主动请求只走 client

统一入口：

HTTP
 ↓
CanClient
 ↓
RequestContext


意义：

后端逻辑收口

后续接 UDS 不用改 API

Stage 1 做完你会发生什么变化？

后端 第一次真正“稳定”

再复杂的功能都能往里塞

不再害怕“后面会推翻”

Stage 2（UDS 单帧能力｜协议开始出现）
核心目标

让系统“会说 UDS”，但不破坏架构

这一阶段不做什么

❌ 不做 ISO-TP
❌ 不做多帧
❌ 不做安全访问

只做 3 个最核心服务

ReadDataByIdentifier (0x22 → 0x62)

ClearDTC (0x14)

RoutineControl（简单 Routine）

正确做法（重点）

不使用 udsoncan 的 Client

只用它的：

编码（build request）

解码（parse response）

请求流程仍然是：

UDS API
 ↓
CanClient
 ↓
RequestContext(match_fn)
 ↓
Adapter


意义：

UDS 成为“插件能力”

Trace / FakeECU / UI 完全不受影响

Stage 2 做完的质变

你已经是“诊断工具”，不是 CAN 工具

UI 可以开始做 UDS 面板

架构正确性被再次验证

Stage 3（ISO-TP & 多帧｜通信能力补齐）
核心目标

让系统支持“真正的 UDS 报文”

这一阶段引入 isotp

但注意：

isotp 在 Adapter 附近

不是在 Client / API 层

你要做的是：

把 RX 的 CANFrameEvent → 送进 isotp reassembler

把完整 payload → 再交给 RequestContext

关键变化

RequestContext 的 match_fn 可能基于：

完整 payload

SID / DID

不再是一帧决定一切

Stage 3 的意义

支持 VIN / 软件版本 / 大 DID

真正对标 OEM 诊断

Stage 4（会话 & 安全｜诊断深水区）
核心目标

支持真实 ECU 的诊断流程

包括：

DiagnosticSessionControl (0x10)

SecurityAccess (0x27)

状态机化的诊断流程

这一阶段你会发现：

👉 幸亏你有 RequestContext + Client

因为：

会话是“长期状态”

请求不是孤立的

Stage 5（工具级能力｜工程体验）

这一阶段不是协议，而是工具价值：

后端

Trace 分析

请求关联（TX ↔ RX）

日志 / 回放

脚本化（Python DSL）

前端

Trace 折叠

UDS 专用视图

请求树 / 时间轴

错误高亮

Stage 6（产品化｜你能拿出去的东西）
可能的形态

Electron 桌面版

插件系统

项目配置 / Profile

真实硬件接入

最重要的一段话（请认真看）

你现在这条路线，是“慢启动、强后劲”的路线

前期看起来绕、啰嗦、抽象
但一旦过了 Stage 1
后面几乎不会返工

如果你一开始：

直接 udsoncan

直接脚本

直接堆功能

👉 项目 100% 会在 Stage 2 死掉。

给你一个“行动版总结”

你未来的 正确节奏 应该是：

现在：Stage 1（请求模型定型）← 最重要
↓
Stage 2（UDS 单帧）
↓
Stage 3（ISO-TP）
↓
Stage 4（会话 / 安全）
