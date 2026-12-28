# ADM Cube 平台文档

[Toolkit 统一部署](https://github.com/adm-cube-infra/Toolkit/blob/main/Deploy.md) · [GHCR 镜像发布与回滚](deployment/ghcr.md) · [双架构镜像锁](deployment/images.lock)

[换 IP 操作手册](operations/change-ip.md) · [组织主页](https://github.com/adm-cube-infra) · [平台设计](architecture/platform-design.md) · [四节点联合验收](deployment/four-nodes.md) · [验收清单](validation/checklist.md) · [开发待办](TODO.md)

[账号、凭据与地址变更](superadmin-guide/changes.md)

ADM Cube 通过 Cube ID 连接计算节点、资源台账、模型网关和论文协作站点。成员从个人中心进入已获授权的服务。管理员可以逐个接入现有服务器，保留原账号的文件归属。

## 安装与验收

[RC8 · ARM64 全新部署与 Overleaf 内层工具验收](validation/rc8.md)

[冷备与恢复](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/backup-restore.md) · [恢复后联合验收](operations/reinstall.md) · [主机地址变更](operations/change-ip.md)

| 目标 | 阅读顺序 |
|---|---|
| 首次搭建 | [选择模块](deployment/README.md) → [Toolkit 统一部署](https://github.com/adm-cube-infra/Toolkit/blob/main/Deploy.md) 或 [组件手动部署](#组件与部署指南) → [逐项验收](validation/checklist.md) |
| 复现已验证版本 | [提交清单](deployment/versions.lock) · [下载工具](deployment/tools/01-checkout.sh) |
| 中断后继续 | [首装排查](operations/installation.md) · [本机只读检查](deployment/tools/02-check.sh) |
| 评估存量账号迁移 | [身份关联](superadmin-guide/identity-mapping.md) |

## 按任务查找

| 我需要做什么 | 从哪里开始 |
|---|---|
| 登录应用、配置 SSH、退出其他设备 | [个人中心](user-guide/personal-center.md) · [会话管理](user-guide/session-management.md) |
| 新成员入组、分配角色、核对撤权 | [权限对照表](admin-guide/iam-permissions.md) · [角色与账号](admin-guide/roles.md) · [同步与回执](admin-guide/push.md) |
| 接入新服务或迁移存量账号 | [应用接入](deployment/cube-access.md) · [身份关联](superadmin-guide/identity-mapping.md) |
| 添加计算节点或带外管理设备 | [计算节点](superadmin-guide/node-enrollment.md) · [BMC](superadmin-guide/bmc-integration.md) |
| 维护内部证书和私钥 | [证书管理与到期通知](superadmin-guide/certificates.md) |
| 排查报表、模型调用或论文站点访问问题 | [Usage](operations/usage-cluster.md) · [AI](operations/ai-rate.md) · [Ayakaleaf](operations/overleaf-cube.md) |
| 理解权限如何生效 | [架构设计](architecture/platform-design.md) · [Web 授权副本](architecture/web-replication.md) |

## 组件与部署指南

| 组件 | 用途 | 指南 |
|---|---|---|
| [SSO](https://github.com/adm-cube-infra/SSO/tree/main) | Cube ID 统一认证、LDAP 和登录主题 | [Deploy.md](https://github.com/adm-cube-infra/SSO/blob/main/Deploy.md) |
| Toolkit | 统一部署和全生命周期维护 | [Toolkit 统一部署](https://github.com/adm-cube-infra/Toolkit/blob/main/Deploy.md) · [命令速查](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/commands.md) · [排查](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/troubleshooting.md) |
| [Portal](https://github.com/adm-cube-infra/Portal/tree/main) | 个人中心、授权、身份关联与策略分发 | [Deploy.md](https://github.com/adm-cube-infra/Portal/blob/main/Deploy.md) |
| [Compute](https://github.com/adm-cube-infra/Compute/tree/main) | 计算节点接入、SSH 与 sudo | [Deploy.md](https://github.com/adm-cube-infra/Compute/blob/main/Deploy.md) |
| [BMC](https://github.com/adm-cube-infra/BMC/tree/main) | 按设备管理 RADIUS 权限 | [Deploy.md](https://github.com/adm-cube-infra/BMC/blob/main/Deploy.md) |
| [Usage](https://github.com/adm-cube-infra/Usage/tree/cube-main) | 资源采集与台账，使用 `cube-main` | [Deploy.md](https://github.com/adm-cube-infra/Usage/blob/cube-main/Deploy.md) |
| [AI](https://github.com/adm-cube-infra/AI/tree/main) | 模型网关和 API Key | [Deploy.md](https://github.com/adm-cube-infra/AI/blob/main/Deploy.md) |
| [Ayakaleaf](https://github.com/adm-cube-infra/Ayakaleaf/tree/cube-server-pro) | 论文协作与 Git Bridge，使用 `cube-server-pro` | [Deploy.md](https://github.com/adm-cube-infra/Ayakaleaf/blob/cube-server-pro/Deploy.md) |

## 维护约定

各组件的 Deploy.md 维护手动部署。Toolkit 管理的站点按其发行手册操作。Docs 维护平台设计、权限、用户和管理员手册、跨组件运维、验收与待办。维护分支会继续更新，复现验收时请使用[版本清单](deployment/versions.lock)。

本站只保存可公开的通用说明。实际凭据、站点配置、业务数据和恢复备份由部署方另行保管。
