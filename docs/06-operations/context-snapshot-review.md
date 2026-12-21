---
title: "Context Snapshot 评审指南"
parent: "06 运维"
nav_order: 4
---

# Context Snapshot 评审指南

> 适用范围：0.1 的 `workbenchbridge snapshot` 输出。它是**非数据型评审件**，用于检查语义契约和治理面；它不是数据导出、访问授权、备份或签名证明。

评审的目标不是证明源系统 ACL 一定生效，而是回答三个问题：

1. 这份快照描述的契约和策略面，是否与本次协作范围一致？
2. 文件里是否混入了业务行、令牌、路径、SQL 或对话内容？
3. 哪些元数据仍然敏感，需要控制传播范围？

## 一页检查表

| 检查项 | 通过标准 | 不通过时 |
| --- | --- | --- |
| 文件身份 | `snapshot_version`、`product.version` 与约定版本一致；`generated_at` 在本次评审窗口内 | 要求重新导出，并记录旧文件不采用 |
| 边界标志 | `boundaries` 三项均为 `false` | 直接拒绝，不进入内容评审 |
| 禁止内容 | 未出现业务行、token、cookie、密码、连接串、文件路径、SQL 语句、prompt 或对话记录 | 直接拒绝，并要求删除敏感内容后重出 |
| Manifest | 指标 owner 不为 `unknown`；定义、口径、单位、敏感级与业务确认一致 | 标记条件通过，要求补充 owner 或口径说明 |
| Policy | 角色、区域、密级、行数、脱敏和拒绝名单符合最小权限 | 标记条件通过或拒绝，视越权面大小而定 |
| Sources | 只有逻辑名称和类型，没有路径或凭据；范围与批准清单一致 | 多出的源按范围扩张处理 |
| Audit | `valid=true`；`checked` 与交付的审计记录可对应；`last_hash` 已登记 | 审计无效则暂停评审，先查审计链 |
| 元数据传播 | 评审记录只保留必要字段，不把完整快照转发到无关群组 | 收回文件，补访问记录 |

## 评审步骤

### 1. 先确认文件身份，不先看内容

记录以下字段：

- `snapshot_version`
- `product.name` / `product.version`
- `generated_at`

0.1 的快照不记录生成者、部署环境和审批单号。因此不能只凭文件判断来源；需要从交付渠道、邮件或工单确认“谁在什么时候导出了这份文件”。如果版本或时间对不上，先要求重出，不要继续审。

### 2. 做一次禁止内容扫描

快照应只包含契约和治理元数据。先检查是否出现：

- 业务行或客户名称（例如演示数据中的 `Alpha Manufacturing`）；
- 用户 token、bearer 凭证、cookie、密码、API key；
- 连接器文件路径、连接串、SQL 语句；
- Workbench prompt、聊天记录或 Agent memory。

可以用已知演示值和常见模式做文本扫描；扫描通过不等于绝对安全，但出现命中就必须停下来。最终判断仍要看 `boundaries` 和实际字段。

### 3. 审 Manifest：契约是否说清楚

重点看：

- 指标 `owner` 是否明确，不能是 `unknown`；
- `definition` 是否说明了公式、时间基准、排除项和区域口径；
- `unit`、`sensitivity`、`version` 是否与业务确认一致；
- `sources` 是否是批准过的逻辑源；
- `dimensions`、`periods`、`default_period` 是否与本次使用场景匹配。

指标定义、公式和 owner 本身可能暴露定价、毛利或组织分工。它们不是业务行，但仍按内部敏感元数据处理。

### 4. 审 Policy：治理面是否最小化

逐个角色检查：

- `clearance` 是否过高；
- `regions` 是否被不必要地设为 `["*"]`；
- `max_rows` 是否足以完成场景，又没有明显放大；
- `mask_fields` 是否覆盖手机号、邮箱等敏感字段；
- `deny_metrics` / `deny_entities` 是否明确；
- `allow_metrics` / `allow_entities` 是否存在不必要的宽名单。

伙伴场景尤其要检查：伙伴角色不应默认拥有全区域、高密级或无限行数。快照只描述策略面，**不包含授权期限、目的、审批人和撤回路径**；这些必须放在单独的 onboarding 记录里，不能拿快照代替授权单。

### 5. 审 Sources：只看逻辑源，不猜连接方式

`sources` 应只有 `name` 和 `type`。如果出现路径、主机名、数据库名、账号或连接串，说明导出边界被破坏，直接拒绝。

同时核对源清单是否与本次批准范围一致。多出一个源，可能意味着查询面扩大；少一个源，可能意味着契约不完整。两种情况都要记录。

### 6. 审 Audit：只把它当锚点

检查：

- `audit.valid` 是否为 `true`；
- `audit.checked` 是否与交付说明一致；
- `audit.last_hash` 是否已写入评审记录。

0.1 的哈希链只能证明本地审计库在该时点通过校验，不是 WORM，也不是外部签名证明。`valid=true` 不能替代运行时的访问审计，也不能证明数据没有出域。若 `valid=false`，暂停评审，先定位 `broken_at`。

### 7. 审 Entities：字段清单是否泄露过多

实体快照包含字段列表、敏感级和脱敏字段。字段名可能暴露业务系统结构，评审时只确认：

- 字段是否属于本次场景必需；
- 敏感字段是否在 `mask_fields` 中；
- 是否出现不应该共享的内部字段名。

如字段清单明显超出场景需要，要求收缩后再重出。

## 伙伴评审的额外边界

伙伴团队审策略面时，快照能回答“角色被允许看什么”，但不能回答“这个伙伴现在被授权做什么”。发时限授权前，还需要单独确认：

- 合作目的和可使用指标；
- 授权起止时间；
- 只读面和禁止面；
- 独立审计与对账方式；
- 撤回路径和联系人。

不要把快照当成合同、授权书或 SLA。完整的伙伴接入记录、时限、独立审计和撤回检查，见[伙伴接入最小检查表](partner-onboarding-checklist.md)。

## 变更评审

0.1 没有内置的快照差异工具。需要比较两个版本时，用通用 JSON diff 工具人工比对，并记录：

- 哪些指标定义或 owner 变了；
- 哪些角色、区域、行数或脱敏规则变了；
- 哪些逻辑源新增或移除；
- 审计锚点是否连续。

不要对外写“已支持快照 diff”或“已支持签名”，这些仍是路线图项。

## 评审结论

| 结论 | 使用条件 |
| --- | --- |
| 通过 | 文件身份、边界、禁止内容、Manifest、Policy、Sources、Audit 均符合约定 |
| 有条件通过 | 仅存在 owner 不清、口径说明不足、字段范围偏宽等可补充问题；列出条件和复审时限 |
| 拒绝 | 出现业务行、令牌、路径、SQL、对话内容，或策略面明显超出批准范围 |
| 暂缓 | 审计无效、版本不匹配、文件来源无法确认，先补齐证据再审 |

## 评审记录模板

```text
snapshot_file:
snapshot_sha256:
snapshot_version:
product_version:
generated_at:
reviewer:
review_date:
decision: pass / conditional / reject / hold
conditions:
forbidden_content_scan: pass / fail
audit: valid=<bool> checked=<n> last_hash=<hash>
sensitive_metadata_notes:
```

文件 SHA-256 只是完整性指纹，用于确认“评审的是这一份文件”，不是签名，也不构成不可抵赖证明。

## 相关文档

- [Context Snapshot 参考](../07-reference/context-snapshot.md)
- [权限与审计模型](../02-architecture/policy-and-audit.md)
- [安全与威胁模型](../03-security/threat-model.md)
- [审计与证据包](audit-evidence.md)
