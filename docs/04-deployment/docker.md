---
title: "Docker 部署"
parent: "04 部署"
nav_order: 3
---

# Docker 部署

> 适合本地演示、内网试点、私有化 PoC。生产还需 TLS、身份、审计、密钥、监控。

## Docker Compose 演示（推荐）

要求：Docker Engine + Compose v2。全新 clone 不需要在宿主机手工执行 `seed-demo`；镜像构建时会生成确定性的演示数据库。

```bash
# 终端 1：仓库根目录
docker compose up --build
```

看到这一行即表示服务已启动：

```text
WorkbenchBridge 0.1.1 listening on http://0.0.0.0:8787/mcp
```

另开一个终端，验证健康检查、允许的查询和审计链：

```bash
# 1. 健康检查：应返回四个 sources
curl -sS http://127.0.0.1:8787/health

# 2. 允许的 finance 查询
curl -sS -X POST http://127.0.0.1:8787/mcp \
  -H 'Authorization: Bearer demo-finance-token' \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"query_metric","arguments":{"metric_name":"net_revenue","filters":{"period":"2026Q4"}}}}' \
  | python3 -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["result"]["structuredContent"], ensure_ascii=False, indent=2))'

# 3. 审计链
curl -sS -H 'X-Admin-Token: demo-admin-token' \
  http://127.0.0.1:8787/admin/audit/verify
```

健康检查预期输出：

```json
{"status": "ok", "name": "workbenchbridge", "version": "0.1.1", "tools": 4, "sources": ["crm", "erp", "finance", "knowledge"]}
```

查询预期结果（只展示 `structuredContent`）：

```json
{
  "metric": "net_revenue",
  "name": "净收入",
  "period": "2026Q4",
  "dimensions": ["region"],
  "rows": [
    {"region": "east", "net_revenue": 315000.0, "orders": 4},
    {"region": "north", "net_revenue": 190000.0, "orders": 1},
    {"region": "south", "net_revenue": 128000.0, "orders": 2}
  ],
  "row_count": 3,
  "unit": "CNY",
  "sources": ["crm.customers", "erp.orders", "finance.payments"],
  "confidence": "high"
}
```

审计链预期输出（全新 `runtime/` 且只调用一次查询时）：

```json
{"valid": true, "checked": 1, "last_hash": "<sha256>"}
```

`checked` 会随调用次数增加；判断标准是 `valid` 为 `true`。

停止：

```bash
docker compose down
```

## Compose 配置

`docker-compose.yml` 提供：

- 端口 `8787`
- `config/` 只读挂载
- `runtime/` 读写挂载，保存 `audit.db`
- `WORKBENCHBRIDGE_HOST=0.0.0.0`，让容器端口可被宿主机访问
- `WORKBENCHBRIDGE_TOKEN` 示例值，仅供本地 demo

演示数据库在镜像构建时由 `seed-demo` 生成，因此 `examples/` 不再从宿主机只读挂载。要替换演示数据，修改 `seed` 数据后重新构建镜像。

`runtime/` 是持久化审计目录：

- 容器重启后审计链保留；
- 删除 `runtime/audit.db` 可重新开始；
- 生产环境应使用持久卷、备份，并把审计事件另送 SIEM/WORM。

## 单独构建与运行

```bash
docker build -t workbenchbridge:0.1.1 .
```

```bash
docker run --rm -p 8787:8787 \
  -e WORKBENCHBRIDGE_HOST=0.0.0.0 \
  -v "$PWD/config:/app/config:ro" \
  -v "$PWD/runtime:/app/runtime" \
  workbenchbridge:0.1.1
```

Windows PowerShell：

```powershell
docker run --rm -p 8787:8787 `
  -e WORKBENCHBRIDGE_HOST=0.0.0.0 `
  -v "${PWD}\config:/app/config:ro" `
  -v "${PWD}\runtime:/app/runtime" `
  workbenchbridge:0.1.1
```

## 健康检查

```bash
curl http://127.0.0.1:8787/health
```

Dockerfile 也内置了容器内健康检查：

```text
http://127.0.0.1:8787/health
```

## 配置

容器内路径：

- `/app/config/config.json`
- `/app/config/manifest.json`
- `/app/config/policy.json`
- `/app/config/users.json`
- `/app/examples/demo/data/*.db`（镜像内演示数据）
- `/app/runtime/audit.db`（挂载卷）

`config.json` 的相对路径是相对 `config/` 目录：

- `../examples/demo/data/crm.db`
- `../runtime/audit.db`

## 生产建议

- 不要用 `demo-*` token。
- 不要暴露 `admin_token`。
- 前面加 TLS/API 网关。
- 连接器用只读凭据/KMS。
- `runtime/` 放持久卷 + 备份；审计另接 SIEM/WORM。
- 限制容器出站（只允许源系统）。
- 加资源限制/健康检查/重启策略。
- 镜像签名/SBOM/漏洞扫描。

## 限制

- MVP 是单进程 SQLite；不适合高并发/HA。
- 容器内没有 OIDC/SAML。
- Dockerfile 以演示为主，不是生产加固镜像。
- 本页描述的是本地 demo，不是生产部署承诺。
