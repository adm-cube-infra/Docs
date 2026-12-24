# Cube AI 模型调用限流

[应用接入](../deployment/cube-access.md) · [AI 部署指南](https://github.com/adm-cube-infra/AI/blob/main/Deploy.md) · [配置示例](https://github.com/adm-cube-infra/AI/blob/main/config.example.yaml)

参考配置开启 `CUBE_V1_ONLY_RATE_LIMIT`，以 `defaults.requests_per_minute: 600` 初始化额度。**同一 AI 用户的所有 Key 每分钟共用 600 次模型请求额度**。实际值以目标实例的后台设置为准。已有数据库中的配置优先于 YAML 初始值。

| 请求 | 是否进入这项计数 |
|---|---|
| 经过认证并进入模型限流中间件的 `/v1/chat/completions`、`/v1/responses` 等 | 是，同一用户跨 Key 和接口共用 |
| 模型列表 `GET /v1/models` | 否，列表可读不代表模型调用成功 |
| 管理页面、个人控制台、登录、退出 | 否 |
| `/v1beta/` 等其他协议 | 在仅限 v1 模式下不计入该额度 |

同一个用户用 Key A 发起 400 次、Key B 发起 200 次，若都落在同一限流窗口且没有额外分组配置，已经用满这项额度。换 IP 或改用另一个入口不会改变用户身份。进入总请求计数后，上游失败也可能消耗次数。

## 账号迁移后的密钥检查

首次部署先等 AI 主服务完成数据库初始化，再启动本站的账号关联服务。关联前可用临时密钥访问受保护的 `/v1/models`。解除并冻结、重新关联后分别验证旧密钥返回 401。重新签发后再更新业务方的凭据，避免把旧密钥失效误判为限流。

## 排查请求失败

1. 先看响应来源和错误信息。收到 429 时区分本站用户限额、渠道或上游限制，检查站点后台的时间窗口、分组和请求数设置。
2. 认证失败时核对 Key 状态、用户是否启用、当前实例访问权和[策略副本](../architecture/web-replication.md)。模型不可用还需检查模型渠道、分组与计费额度。
3. 网页提示“登录会话已达上限”时，进入[服务会话](../user-guide/session-management.md)退出闲置登录。调整每分钟请求数不会释放网页登录名额。

免 Access 的 API 路径仍要验证业务凭据。退出网页不会撤销 API Key。收回实例使用权后，等待本站收到拒绝策略，另行核对旧 Key 已不可用。多副本部署时需核实计数存储是否共享，不能把各进程的内存计数视作全站总额。

[限流实现](https://github.com/adm-cube-infra/AI/blob/main/middleware/model-rate-limit.go) · [跨接口计数用例](https://github.com/adm-cube-infra/AI/blob/main/middleware/cube_rate_test.go)

应用进入维护后，Key 暂时无法访问。仅轮换实例接入密钥并恢复服务时，原先获授权用户的模型 Key 继续有效。禁用用户或撤销应用使用权会使旧 Key 失效，重新授权后需要新建。旧版本已撤销的 Key 不会因升级自动恢复。
