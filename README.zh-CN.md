# WorkbenchBridge · 智台桥

**企业上下文契约层 + 轻运行时；在多 Host、多事业部与伙伴场景下延伸为受治理的互操作控制面。**

**快速入口：** [5 分钟快速开始](docs/04-deployment/quickstart.md) · [架构总览](docs/02-architecture/architecture-overview.md) · [安全与威胁模型](docs/03-security/threat-model.md) · [适合新手的任务](https://github.com/agentshow/workbenchbridge/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) · [讨论区](https://github.com/agentshow/workbenchbridge/discussions)

![WorkbenchBridge](docs/assets/social-preview.png)

[![CI](https://github.com/agentshow/workbenchbridge/actions/workflows/ci.yml/badge.svg)](https://github.com/agentshow/workbenchbridge/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](pyproject.toml)

> AI 工作台在会议室里演示很容易，在真实企业里部署很难。WorkbenchBridge 就站在中间：一个受治理的 MCP 端点、一份企业自有的语义契约、一个权限与审计边界、多个数据源连接器。

**状态：0.1 MVP。** 已经可以运行、已有测试，但还不是生产认证版本。它使用演示 Bearer token 和 SQLite 演示连接器；在完成[生产检查表](docs/04-deployment/production-checklist.md)中的身份与源端授权检查前，不要接入真实业务数据。

**一键验证：** [一键自检](docs/04-deployment/quickstart.md#一键自检)会检查版本、演示数据、`/health`、允许与拒绝的查询和审计链；最后一行应为 `All quickstart checks passed`。

---

## 它解决什么问题

没有桥时，每个 AI 工作台都要直连每个部门应用。集成矩阵随“工作台数量 × 数据源数量”增长；每个工作台还各自保存一份口径、权限规则和日志。

有桥时，工作台只连一个受治理的端点。数据留在原系统；口径、权限和审计留在企业手里。

```mermaid
flowchart LR
    U1[事业部 A 的员工] --> H1[AI 工作台 A]
    U2[事业部 B 的员工] --> H2[AI 工作台 B]
    H1 -->|MCP + 员工身份| B[WorkbenchBridge]
    H2 -->|MCP + 员工身份| B
    B --> M[企业语义清单]
    B --> P[策略与审计]
    B --> C[连接器]
    C --> S1[CRM]
    C --> S2[ERP]
    C --> S3[财务]
    C --> S4[文档/知识库]
```

桥默认不把业务行持久化成一个新数据库。它做的是翻译意图、执行权限、在需要时做有界 Join、组装带引用的上下文包，并记录这次访问。

---

## 是什么 / 不是什么

| 是 | 不是 |
| --- | --- |
| 企业上下文契约层 + 轻运行时 | 数据库、数据仓库、“唯一企业大库” |
| 任何兼容 MCP 的工作台都能调用的中立服务 | 另一个 AI 工作台、聊天界面或 Agent 平台 |
| 源系统前面的策略执行点和审计边界 | 工作台自身登录、空间权限、UI 的替代品 |
| 企业自有的语义清单 | 一堆写死在厂商提示词里的业务逻辑 |
| 能跨源联邦查询的连接器枢纽 | 数据复制或 ETL 平台 |

---

## MVP 包含什么

- **一个 MCP 端点**：HTTP `POST /mcp`（JSON-RPC 2.0）+ stdio 传输。
- **四个意图工具**：`search_context`、`describe_metric`、`query_metric`、`get_entity_profile`。
- **企业语义清单**：指标定义、公式、负责人、期间、维度、数据源映射、实体定义。
- **服务端权限**：角色密级、区域范围、字段脱敏、行数上限、显式拒绝名单。
- **防篡改审计**：SQLite 追加式哈希链，`verify-audit` 可校验；不是 WORM/SIEM/合规证据包。
- **Context Snapshot 预览**：`snapshot` 导出语义契约、策略角色、逻辑源与审计锚点；不含业务行、令牌或连接器路径。
- **跨源查询**：一个 SQLite 联邦连接，用 `ATTACH DATABASE` 演示 CRM + ERP + 财务的受治理 Join。
- **零第三方运行时依赖**：Python 3.11+ 标准库。
- **演示数据 + 34 项测试定义**（本地运行 33 项；Docker Compose smoke 仅在 CI 运行）：覆盖 Manifest 校验、权限边界、脱敏、跨源 Join、MCP 调用、审计篡改检测和 Snapshot 泄漏检查。

MVP 故意做小。它证明机制，不证明整个产品。

---

## 快速开始

要求 Python 3.11+。

### Windows PowerShell

```powershell
git clone https://github.com/agentshow/workbenchbridge.git
cd workbenchbridge
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
python -m workbenchbridge seed-demo
python -m workbenchbridge --config config/config.json serve
```

### macOS/Linux

```bash
git clone https://github.com/agentshow/workbenchbridge.git
cd workbenchbridge
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m workbenchbridge seed-demo
python -m workbenchbridge --config config/config.json serve
```

服务默认在 `http://127.0.0.1:8787`。健康检查：

```bash
curl http://127.0.0.1:8787/health
```

命令行调用：

```powershell
python -m workbenchbridge --config config/config.json call `
  --tool query_metric `
  --user demo-finance-token `
  --args '{"metric_name":"net_revenue","filters":{"period":"2026Q4"}}'
```

预期结果：华东 315000、华南 128000、华北 190000，单位 CNY，并附带定义、来源、置信度。

### 一键自检

```powershell
# Windows PowerShell
powershell -ExecutionPolicy Bypass -File scripts\quickstart-smoke.ps1
```

```bash
# macOS/Linux
bash scripts/quickstart-smoke.sh
```

脚本会自己启动服务，依次检查版本、演示数据、`/health`、允许的财务查询、被拒绝的实习生查询和审计链，然后停止自己启动的服务。退出码为 `0` 且最后一行是 `All quickstart checks passed`，表示演示路径正常。

### 演示身份

| Token | 角色 | 能看到什么 |
| --- | --- | --- |
| `demo-sales-token` | 销售 | 仅华东；PII 脱敏；仅内部文档 |
| `demo-finance-token` | 财务 | 全部区域；不脱敏；机密文档 |
| `demo-intern-token` | 实习生 | 仅华东；不能看净收入；不能看客户画像 |

这些 token 只是演示数据，绝不要用于生产。

---

## 接入 AI 工作台

任何支持 HTTP MCP 的工作台都可以连接：

```text
URL:   http://127.0.0.1:8787/mcp
Auth:  Authorization: Bearer <user-token>
Name:  workbenchbridge
```

桌面工作台用 stdio 启动：

```json
{
  "mcpServers": {
    "workbenchbridge": {
      "command": "python",
      "args": ["-m", "workbenchbridge", "--config", "config/config.json", "stdio"],
      "env": {
        "WORKBENCHBRIDGE_TOKEN": "demo-finance-token",
        "PYTHONPATH": "src"
      }
    }
  }
}
```

> 工作台连接不是信任边界。桥仍然对每次调用认证员工、执行策略。

---

## 四个工具

| 工具 | 用途 | 关键护栏 |
| --- | --- | --- |
| `search_context` | 检索企业知识，返回带引用片段 | 文档密级与区域过滤 |
| `describe_metric` | 解释指标：公式、负责人、版本、来源、期间 | 指标拒绝名单 |
| `query_metric` | 按权限查询指标 | 模型不写 SQL；SQL 来自清单；注入区域过滤与行数上限 |
| `get_entity_profile` | 返回脱敏后的实体画像与关联记录 | 实体密级、区域、字段脱敏、关联记录上限 |

完整 schema 与错误码：[MCP 工具参考](docs/07-reference/mcp-tools.md)。

---

## 核心设计原则

1. **数据留在源系统。** 桥只存定义、策略和审计，不存业务行。
2. **意义归企业所有。** 指标与 Join 放在有负责人、有版本的清单里，不放在厂商提示词里。
3. **模型不写 SQL。** 模型只表达意图；桥从清单渲染经过审核的查询。
4. **默认拒绝。** 认证、密级、区域、脱敏、行数上限都在服务端执行。
5. **每次访问可解释。** 响应带定义、来源、期间、置信度和审计事件。
6. **中立是结构性的。** 核心协议路径没有针对某家工作台的分支；工作台可替换。
7. **私有化是光谱，不是口号。** 桥把策略、日志、密钥留在企业，并最小化外发；但当 SaaS 工作台仍会收到上下文包时，不能承诺“数据零出域”。

---

## 为什么叫 WorkbenchBridge

- **Workbench**：产品存在的目的是让 AI 工作台可部署，而不是自己变成工作台。
- **Bridge**：连接本不该硬连的两端——工作台，以及企业的系统、意义与控制。

中文名：**智台桥** — 智（AI/智能）+ 台（工作台）+ 桥（连接与转换）。

对工作台厂商，桥是一层可复用的部署层：FDE 的工作从“每个客户重写连接、口径、审计”转为“配置一份受治理的契约”。对企业，桥是一层控制层：语义、策略、审计留在企业；换工作台或换部门应用时，不必把另一边重做。

旧工作名 `ContextBridge` 只保留为历史/技术代号。

---

## 文档入口

- [English docs](docs/en/index.md)：面向海外用户的英文核心文档。
- [为什么是 WorkbenchBridge](docs/00-overview/why-workbenchbridge.md)：一页纸叙事。
- [架构总览](docs/02-architecture/architecture-overview.md)
- [数据流与 MCP 拓扑](docs/02-architecture/data-flow-and-mcp-topology.md)
- [语义契约规范](docs/02-architecture/semantic-contract.md)
- [权限与审计模型](docs/02-architecture/policy-and-audit.md)
- [安全与威胁模型](docs/03-security/threat-model.md)
- [私有化部署与数据边界](docs/03-security/private-deployment.md)
- [快速开始](docs/04-deployment/quickstart.md)
- [生产检查表](docs/04-deployment/production-checklist.md)
- [开源治理](docs/05-open-source/governance.md)
- [许可证与商标](LICENSING.md)
- [支持](SUPPORT.md)
- [路线图](ROADMAP.md)

---

## 许可证与商标

核心是 **Apache-2.0**。你可以运行、fork、嵌入内部平台，或为它开发连接器。核心不要求 CLA，贡献使用 DCO 签核。

商标 **WorkbenchBridge / 智台桥** 与代码许可证分离。fork 可以存在，但不能冒充官方项目。本仓库不发布价格、客户条款或商业承诺。

许可证边界见 [LICENSING.md](LICENSING.md)，品牌规则见 [TRADEMARK.md](TRADEMARK.md)。

---

## 参与贡献

- 先读 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。
- 使用 DCO sign-off（`git commit -s`）；核心不要求 CLA。
- 安全问题不要开公开 issue，见 [SECURITY.md](SECURITY.md)。
- 新手任务带 `good first issue` 标签。
- 连接器需求使用 connector request 模板。
- 维护者与响应时效：[MAINTAINERS.md](MAINTAINERS.md)。

---

## 生产前必读的限制

- SQLite 连接器是演示级；生产连接器需要只读凭据、连接池、超时、限流、源端查询下推。
- 演示 Bearer token 不是身份提供商；生产需要 OIDC/SAML、token exchange、按员工的源系统凭据。
- 审计是本地哈希链，不是 WORM 存储，也未接 SIEM。
- 没有 HA、水平扩展、策略 UI、管理台、连接器市场。
- 没有已验证的 Host 兼容矩阵。“任何 MCP 工作台”只表示协议层兼容，不表示已验证远程 MCP、管理员下发、每用户身份透传或 resources/prompts 支持。
- 4 个工具是刻意收窄的；旧研究报告里的 9 工具是路线图，不是当前 API。
- Context Snapshot 是评审锚点，不是数据导出、访问授权或签名证明。
- 私有桥不等于零出域：SaaS 工作台仍会收到组装后的上下文包。见[私有化部署](docs/03-security/private-deployment.md)。

---

## 许可证

Apache License 2.0。见 [LICENSE](LICENSE) 与 [NOTICE](NOTICE)。
