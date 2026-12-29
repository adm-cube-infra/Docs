# Ayakaleaf 与 Cube ID

[文档导航](../README.md) · [Ayakaleaf 部署指南](https://github.com/adm-cube-infra/Ayakaleaf/blob/cube-server-pro/Deploy.md) · [身份关联](../superadmin-guide/identity-mapping.md)

使用 **cube-server-pro** 分支部署 Cube 集成。独立维护的 `server-pro` 分支不能替代它。每个站点分别保管数据、OIDC 客户端、接收端凭据和 `variables.env`。使用 Compose 或 Toolkit 均须匹配所选站点的配置。

## 现有站点首次加入

先迁站，再关联成员。参阅[独立站迁入与回退](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/overleaf.md#独立站首次迁入)。在门户登记 Overleaf 后，将配置交给目标机管理员。先在新目录运行 `bin/migrate --check /旧站目录`。只保留了旧站的 `config` 和 `data` 时，也可直接指定冷副本的根目录。确认原站停机后执行 `bin/migrate /旧站目录`，核对计划后运行 `bin/up`。确认原账号、项目和分享可用，再由 IAM 超级管理员逐个关联。保留一个独立应急管理员。

## 登录和账号归属

门户进入 `/oidc/login`，回调地址为同站的 `/oidc/login/callback`。内外网访问分别回到原入口。全站可按外部协作需要免 Access，项目权限和站点登录仍然有效。公开自助注册、邀请协作和获准的 SSO 首次建号需分别核对。

按 OIDC 提供方与稳定身份标识判断绑定关系。相同邮箱不能证明是同一账号。已有项目要保留原作者身份时，先确认该实例的迁移能力。不要先让成员重复建号，也不要通过手改邮箱合并身份。受管身份的授权和解绑由 IAM 管理。

## 站点管理界面怎样判断

| 情况 | 预期结果 |
|---|---|
| 受管成员获管理权 | 管理标记来自 Cube ID，显示 `Admin · Cube ID` |
| 独立管理员 | 使用站点本地管理员字段，显示 `Admin · Local` |
| 仅撤销管理员 | 保留已有普通访问权，后续受保护的管理操作重新检查资格 |
| 禁用 Cube ID 或收回本站访问 | 受管账号出现 Cube ID 禁用状态，已有会话和 Git Token 不能绕过授权检查 |
| 站点本地同时禁用 | 两项限制分别生效，只恢复其中一项仍不能访问 |

管理列表展示最近同步的角色。已打开页面可能留有旧按钮或旧内容，刷新后再核对标签。MongoDB 中的 `CUBE_ADMIN`、`CUBE_SUSPENDED` 与本地管理员、禁用字段分开。排查时先看策略回执、本站状态接口和清理任务，避免手工覆盖状态。

## 正在编辑或使用 Git 时

权限变化先送到本站[授权副本](../architecture/web-replication.md)。受管请求按本站状态判断，实时连接在操作和周期复核时处理失效。参考配置中 `CUBE_RECHECK_MS=10000`、`CUBE_SYNC_MS=30000`，分别用于复核与同步。网络和队列延迟会影响总耗时。页面残留内容无法远程收回，未同步编辑可能无法保存。

退出当前网页只结束对应登录。禁用或撤权则要验证新的 Git 操作亦被拒绝。用有权项目的 Git 地址执行 `git ls-remote`，按提示输入令牌。不要把令牌写进 URL、命令历史或截图。

## 迁移已有账号

本地管理员迁入后仅通过该实例的 Cube ID 管理权限生效，站点管理列表应显示 Cube 来源。恢复独立登录后成为普通用户。判断分享是否保留时应使用普通协作者核对原项目，站点管理员可能具备直接访问权限。

按[身份关联流程](../superadmin-guide/identity-mapping.md)核对目标实例和项目归属。站点应部署与 Portal 配套的关联服务。解除并冻结后验证旧浏览器会话和 Git Token 均失效。重新关联后核对原项目仍在、旧令牌仍被拒绝，再签发新令牌。

## 维护

进入维护期间，Cube 用户的 Git 请求会被拒绝。仅轮换站点接入密钥并恢复后，原 Git Token 仍可用。撤销应用使用权后再授权，用户要重新生成 Git Token。旧版本已经删除的令牌无法恢复。

- `CUBE_STATUS_URL` 指向本站可通过 HTTPS 访问的状态网关，`CUBE_TOKEN` 必须匹配。可选 `CUBE_TLS_SPKI_SHA256` 用于指定公钥校验。多站点使用各自的虚拟主机和令牌。
- 站点可用但账号状态不更新时，依次检查实例、接收版本、状态接口和 Web 日志。Git 单独失败时继续查 Git Bridge 路径、证书及项目授权。
- 升级前保留 MongoDB、项目数据、Git 数据、环境配置和旧镜像。维护前先等门户收到最终回执。沙箱编译镜像另见 [TeX Live 指南](https://github.com/adm-cube-infra/Ayakaleaf-texlive-full/blob/main/Deploy.md)。
