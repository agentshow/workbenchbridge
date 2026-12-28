---
title: "贡献者路线图"
parent: "05 开源"
nav_order: 4
---

# 贡献者路线图

> 这是公开的贡献队列，不是交付承诺。每个条目都应该拆成可独立 review 的小 PR；涉及核心运行时/安全/协议的条目先开 issue 或 RFC。

## 当前基线

- 0.1 MVP：4 个 MCP tools、语义 Manifest、策略、SQLite 哈希链审计、SQLite 联邦演示、HTTP + stdio、snapshot 预览、34 项测试定义（本地 33 项，Compose smoke 仅在 CI）。
- 0.1 不支持 MCP `resources`/`prompts`，不支持多租户/伙伴边界/BU peering。
- 产品定位是“企业上下文契约层 + 轻运行时”，多 Host/多 BU/伙伴场景下延伸为互操作控制面；代码仍按 0.1 的边界推进。

## 优先级

### P0 · 现在可以做（docs / tests / examples）

1. **Host 接入示例**：Claude Desktop、Cursor、VS Code、通用 HTTP/stdio；每个示例给出最小配置和已知限制。
2. **Host 兼容矩阵**：记录远程 MCP、管理员配置下发、每用户身份传递、tools 稳定性和 resources/prompts 支持；未实测的 Host 不写成“已验证”。
3. **多 Host 一致性测试**：同一指标在两个 Host 下返回相同结果；只做工具层，不引入新运行时。
4. **错误信息与排障**：把常见失败（token、schema、policy deny、SQLite demo）写成可执行步骤。
5. **文档校对/翻译**：中英文术语一致；不夸大 0.1 能力。

**验收：** CI 绿、DCO、无新依赖、不触碰 `.github/workflows/*`。

### P1 · 0.2 互操作基础（需要 owner review）

1. **Context Snapshot 评审指南（已完成 #25）**：`docs/06-operations/context-snapshot-review.md` 已覆盖评审清单、禁止字段、策略面与审计锚点检查；0.1 仍不做签名或差异引擎。
2. **MCP resources 最小集**：`context://manifest`、`context://metric/<name>`；只读、按用户身份鉴权、返回引用；不把资源当绕过策略的后门。先验证目标 Host 真的消费 resources。
3. **Host & Agent Registry**：配置哪些 Host/Agent 类型被允许、能用哪些工具、审计标签是什么；支持吊销。
4. **最小身份接入**：验证 IdP JWT，提取 user/tenant/group/clearance 并映射策略；完整 Token Exchange 仍在 0.3。
5. **伙伴租户最小实现**：独立 token/tenant、工具白名单、时限、行过滤；先做设计 + 测试，不做“通用多租户平台”。
6. **Manifest JSON Schema + 校验 CLI（进行中 #37）**：为语义契约提供编辑器 schema 与零依赖校验命令；不替代连接器只读与身份校验。

**验收：** schema/测试/威胁模型更新；至少一个负向测试（越权必须失败）；不改变 0.1 默认行为。

### P2 · 0.3 身份与联邦（RFC first）

1. **OIDC + Token Exchange**：用户身份到源系统 ACL 的受控交换；禁止共享服务账号。
2. **策略版本/审批/回滚**：策略即代码；变更可审计、可回滚。
3. **BU peering**：总部控制面 + 事业部边缘；跨 BU 只交换上下文包/聚合结果；双记账；最小分组规模、抑制规则、查询次数/差值检测。
4. **Context Packet 交接**：事实、定义、来源、策略、审计锚点、过期时间；不携带 token；下游重新认证与执行策略。

**验收：** 威胁模型、回滚演练、跨租户负向测试、owner 确认。

### P3 · 0.4 / 1.0（可靠性）

- 审计 JSONL 导出/保留；HA；连接器一致性测试；升级/回滚/备份演练；SBOM/签名镜像；3+ Host 兼容矩阵。

## 一个 PR 的尺度

- 目标：一个 PR 能在 30 分钟内被 review 完。
- 最多 5–8 个文件；不要把一个功能、一次重构和一次文档翻译混在一起。
- 行为变更必须带测试；只改文档也必须跑 CI。
- 不提交 token、客户数据、PII、内部地址或未公开的商业条款。

## 贡献节奏

维护者会按“一个小 PR + 一次清晰说明”的节奏推进，不批量刷 PR，也不制造虚假互动。欢迎围绕一个具体 issue 提交；如果你的方向与当前队列冲突，先开 Discussion。

## 相关文档

- [`AGENTS.md`](../../AGENTS.md)
- [`docs/01-product/product-definition.md`](../01-product/product-definition.md)
- [`docs/01-product/interoperable-context.md`](../01-product/interoperable-context.md)
- [`CONTRIBUTING.md`](../../CONTRIBUTING.md)
