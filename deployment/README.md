# 选择部署方式

[文档首页](../README.md) · [门户接入](cube-access.md) · [四节点联合验收](four-nodes.md) · [验收清单](../validation/checklist.md)

| 场景 | 入口 |
|---|---|
| 管理端与业务同机，接入两台存量计算机 | [三机正式切换手册](three-hosts.md) · [RC14 演练](../validation/rc14-three-hosts.md) |
| 首次建设完整平台，或已拿到门户签发的配置 | [Toolkit 统一部署](https://github.com/adm-cube-infra/Toolkit/blob/main/Deploy.md) · [主机准备](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/preparation.md) · [配置参考](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/configuration.md) |
| 只运行身份认证 | [SSO 手动部署](https://github.com/adm-cube-infra/SSO/blob/main/Deploy.md) |
| 直接管理各组件配置、源码或 Compose | [各组件手动部署](../README.md#组件与部署指南) · [手动部署故障定位](../operations/installation.md) |
| 独立运营论文站点 | [Ayakaleaf-toolkit](https://github.com/adm-cube-infra/Ayakaleaf-toolkit/blob/master/Deploy.md) |
| 维护参考 Compose 的镜像 | [GHCR 发布与回滚](ghcr.md) · [镜像清单](images.lock) |

同一实例只使用一种方式维护。准备接管已有平台时，先核对安装方式、数据位置、实例身份及恢复材料。

## 上线前核对

- 对已有账号先做[身份关联预览](../superadmin-guide/identity-mapping.md)，再分配使用权。对照原目录、项目、账目和令牌状态。
- 在[策略回执](../admin-guide/push.md)中逐项检查，使用普通成员和管理员分别验证允许与拒绝。
- 单独备份数据库、业务文件、站点配置和密钥。迁移运行中的平台需要这些材料。
