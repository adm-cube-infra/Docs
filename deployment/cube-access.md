# 从 Cube ID 接入应用

[文档导航](../README.md) · [权限对照](../admin-guide/iam-permissions.md) · [身份关联](../superadmin-guide/identity-mapping.md)

## 先选入口

只需要统一登录和目录服务时，可以独立安装 SSO。要在网页中管理成员、角色、会话和应用，在同一台管理机安装 Portal。门户使用独立域名和 OIDC 客户端，认证、修改密码和原生管理后台仍由 Cube ID 提供。

完整安装后，应用管理列出管理节点、Cube Portal 和 Cube ID 认证服务。超级管理员可先接入业务站点，也可先接入计算节点。各实例都有自己的授权范围。两套 AI 或台账即便显示同一个成员，也不会自动共享权限、账号和数据。

首次部署先核对[仓库及分支](../README.md)。Usage 使用 `cube-main`，Ayakaleaf 使用 `cube-server-pro`。构建机需要代理时，分别核对 Docker 守护进程与实际执行 BuildKit 命令的终端。

| 需要接入的对象 | 从哪里开始 | 接入后还要做什么 |
|---|---|---|
| AI、Overleaf、Usage | 授权管理 → 应用管理 | 部署业务站点和策略接收端，确认启用后再授权 |
| 通用 OIDC 客户端 | 应用管理 → 通用 OIDC | 在业务方配置客户端和回调，单独确认退出和撤权能力 |
| 计算节点 | [计算节点接入](../superadmin-guide/node-enrollment.md) | 在节点执行安装命令，核对指纹后确认启用 |
| BMC | [BMC 接入](../superadmin-guide/bmc-integration.md) | 在设备配置 RADIUS，再回门户启用 |
| 已有本地账号 | [身份关联](../superadmin-guide/identity-mapping.md) | 分实例核实归属，先确认对应适配器支持当前实例，再安排首次登录 |

## 登记 Web 实例

1. 为实例选一个能区分用途的名称和独立的内网 HTTPS 入口。需要外网时同时填写不同的公网入口。入口填写站点根地址，不能包含登录路径或查询串。
2. 通用 OIDC 应用填写与内网入口同源的回调地址。集成应用的回调见下表。Usage 可手选计算节点或跟随全部计算节点，后续可调整范围，采集服务另行安装。
3. 登记成功后等待策略生效。使用 [Toolkit](toolkit.md) 接入 AI、Usage 或 Ayakaleaf 时，下载 config.yaml 并在对应主机执行 `bin/up`。采用手动方式时打开“手动接入配置”，按对应仓库的 Deploy.md 保存该实例配置，限制读取权限。每个实例分别管理客户端密钥、端口、目录和持久化数据。
4. 启动服务并检查内网连通性。AI、Overleaf、Usage 默认通过本站的 `/cube-module/snapshot` 接收策略。启用时门户校验接收端和身份关联服务。AI 与 Overleaf 需先部署本站关联容器。
5. 启用后分配访问权，用有权和无权的成员分别核对。外网需另外准备 DNS、代理和访问策略。入口登记本身不会发布公网服务。

| 应用 | 门户进入路径 | OIDC 回调路径 |
|---|---|---|
| [Cube AI](../operations/ai-rate.md) | `/sign-in?via=cube` | `/oauth/oidc` |
| [Overleaf](../operations/overleaf-cube.md) | `/oidc/login` | `/oidc/login/callback` |
| [Usage](../operations/usage-cluster.md) | `/auth/cube` | `/auth/callback` |

## 维护与移除

已启用的实例可以进入维护或停用。维护期间可重新启用或转为停用。待启用和已停用的实例可以移除。**对使用策略副本的站点，先在门户停用，等最终拒绝策略收到回执，再关闭业务主机。** 提前断电会使确认停在同步阶段。

改名保留实例身份。移除后重新登记会生成新身份和密钥，旧授权不会跟着名称转移。业务数据库、文件、独立账号和公网路由各有自己的生命周期，移除前分别安排备份、交接和下线。

[应用登记实现](https://github.com/adm-cube-infra/Portal/blob/main/policy/modules.py) · [Web 授权副本](../architecture/web-replication.md)
