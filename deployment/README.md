# 从空白环境部署 ADM Cube

[GHCR 镜像发布与回滚](ghcr.md) · [双架构镜像锁](images.lock) · [Toolkit 统一部署](toolkit.md)

[文档导航](../README.md) · [应用接入](cube-access.md) · [四节点图文手册](four-nodes.md) · [验收清单](../validation/checklist.md) · [中断后继续](../operations/installation.md)

首次部署建议按 [Toolkit 操作流程](toolkit.md) 安装。希望手工维护各个组件时，按[四节点手册](four-nodes.md)逐步执行。若已有门户，直接阅读下方目标模块及相应仓库的升级说明。

独立业务主机需能访问管理端。先在管理机完成门户和 SSO 部署，再逐个接入业务实例，最后按[验收清单](../validation/checklist.md)复核。

## 先建立管理入口

1. 准备管理机地址、时间同步、域名解析、HTTPS 证书和可用的软件源。若使用模板克隆，新机器在登记前应有独立的 machine-id 和 SSH 主机密钥。接入已有机器时先清点并保留原身份和文件。
2. 按 [SSO 指南](https://github.com/adm-cube-infra/SSO/blob/main/Deploy.md) 部署统一认证。等数据库迁移和登录主题安装完成，验证浏览器登录、证书链和 LDAPS 目录查询。只需独立认证时可以停在这里。
3. 在同一台管理机按 [Portal 指南](https://github.com/adm-cube-infra/Portal/blob/main/Deploy.md) 部署门户。配置邮件服务，汇总存量用户名和 UID，保留本地应急入口。创建测试成员，检查登录、授权预览和策略回执。

## 按需添加模块

| 模块 | 接入与验收 |
|---|---|
| Compute | [逐台登记](../superadmin-guide/node-enrollment.md)，核对主机指纹。使用普通账号验证授权和拒绝，检查原主目录 |
| Usage | 使用 `cube-main`。允许先空载启动。随后设置[节点范围与采集](../operations/usage-cluster.md)，核对快照和个人报表 |
| AI | 按实例登记。数据库初始化后启动账号关联服务，验证登录和[密钥权限](../operations/ai-rate.md) |
| Ayakaleaf | 使用 `cube-server-pro`。构建 Web 和 Git Bridge，验证[项目及 Git 访问](../operations/overleaf-cube.md) |
| BMC | [按设备登记](../superadmin-guide/bmc-integration.md)，保留设备本地应急账号。空白安装时不监听 RADIUS |

各模块的命令见[组件部署指南](../README.md#组件与部署指南)。计算节点和台账可以分别接入。若要看见用量，还需部署采集器、配置传输并核实历史记录归属。外网入口可在内网验收后按需配置。

## 上线前核对

- 对已有账号先做[身份关联预览](../superadmin-guide/identity-mapping.md)，再分配使用权。对照原目录、项目、账目和令牌状态。
- 在[策略回执](../admin-guide/push.md)中逐项检查，使用普通成员和管理员分别验证允许与拒绝。
- 单独备份数据库、业务文件、站点配置和密钥。迁移运行中的平台需要这些材料。
