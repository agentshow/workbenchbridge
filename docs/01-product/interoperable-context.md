---
title: "上下文互操作与 WorkbenchBridge 的边界"
parent: "01 产品"
nav_order: 2
---

# 上下文互操作与 WorkbenchBridge 的边界

## 为什么现在讨论这个

2026 年 12 月，OpenAI、NVIDIA、Microsoft 和 Notion 发起 **Interoperable Context（上下文互操作）** 倡议，提出让不同平台的 Agent 共享知识库、复用 Skills/Plugins/指令，并接续处理其他 Agent 的工作成果。公开信把现有标准作为基础：MCP、`AGENTS.md`、Agent Skills、Agent Plugins。

这对 WorkbenchBridge 是方向上的确认，但不是“我们已经做到了”的证明。WorkbenchBridge 的差异点是：**企业自有的语义、身份、策略、审计和边界**，而不是另做一个 Agent 平台。

## 三类互操作，WorkbenchBridge 各做什么

| 互操作场景 | 公开信的目标 | WorkbenchBridge 的定位 | 当前状态 |
| --- | --- | --- | --- |
| 共享知识库 | 多个 Agent 读同一套业务资料 | 通过受治理的 `search_context` 和只读 resources 暴露知识；权限在服务端执行 | 搜索已实现；resources 未实现 |
| 复用 Skills / Plugins / 指令 | 换 Agent 不重配技能和工作流 | 提供 `AGENTS.md` 与部署 Skill；把“接源/建语义域”的方法沉淀为可复用资产 | `AGENTS.md` 已加入；Skill 化仍在规划 |
| 跨 Agent 传递成果 | 一个 Agent 的文档成为另一个 Agent 的输入 | 设计 **Context Packet**：事实、定义、来源、策略、审计锚点、交接时限；不携带原始明细、token 或连接器凭证；接收方必须重新认证与授权 | 规范草案；未实现 |

## 四项基础标准的位置

| 标准 | 解决什么 | WorkbenchBridge 的态度 |
| --- | --- | --- |
| **MCP** | Agent 连接工具/数据源 | 北向主协议；但 MCP 本身不是权限和审计层 |
| **AGENTS.md** | 项目级指令：构建、测试、规范 | 采用；仓库根目录提供，供人类和 AI 贡献者共用 |
| **Agent Skills** | 可复用任务知识与流程 | 采用其“技能包”思路；不把 Skill 当成运行时 |
| **Agent Plugins** | Skills + MCP 的可移植打包 | 关注；当前不做重打包平台，避免范围膨胀 |

## 不做什么

- 不做“通用上下文仓库”：不把企业所有文档、表格、聊天记录都复制进来。
- 不做“任意 Agent 自动同步”：没有身份、目的、范围、时限的同步，就是把权限边界拆掉。
- 不做“多租户共享工作区”：0.1 不是多租户产品；伙伴/事业部边界要独立设计。
- 不宣称“完全兼容 Interoperable Context”：目前只是方向对齐，缺少 conformance test。

## 下一步（0.2 优先级）

1. **`AGENTS.md`**：让任何支持该文件的 Agent 读到同一套项目规则。
2. **Context Snapshot**：导出/导入语义契约、策略摘要、来源、版本、审计锚点；默认不导出原始业务数据。
3. **MCP resources/prompts 最小集**：`context://manifest`、`context://metric/<name>`、受控任务模板。
4. **Host & Agent Registry**：企业知道哪些 Host/Agent 被允许接入、能用哪些工具。
5. **Context Packet 规范**：定义交接包的最小字段、签名/摘要、过期与下游策略再执行；`allowed_next_agents` 只是元数据声明，不是访问控制；签名前不得跨组织使用。
6. **一致性测试**：两个 Host 对同一指标/同一资源的结果是否一致；伙伴边界是否能被绕过。
7. **Host 兼容矩阵**：在投入 resources/prompts 前，先验证目标 Host 是否真的消费这些能力，以及是否支持远程 MCP、管理员下发与每用户身份传递。

## 判断标准

不是“能不能互通”，而是：

- 互通之后，企业是否还能回答“谁在什么时候、为什么、看了什么”？
- 换一个 Agent 后，语义和权限是否仍然一致？
- 伙伴退出后，授权是否能撤回、数据是否能停止流动？
- 一个 Agent 的成果交给另一个 Agent 时，是否会把不该给的数据夹带过去？

如果这四个问题答不上来，互操作就只是演示，不是企业能力。
