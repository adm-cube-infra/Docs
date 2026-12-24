# 从 Git 独立部署四节点 · 2026-12-24

[部署手册](../deployment/four-nodes.md) · [验收清单](checklist.md) · [此前的迁移及撤权测试](internal-regression.md)

在四台重新克隆的 Debian 13 虚拟机上，仅根据 Git 说明和环境参数安装。M 承载管理面及三个业务站点，C1、C2 模拟存量服务器，C3 模拟新机器。重新下载源码和构建业务镜像。Ayakaleaf 采用固定摘要的上游运行环境。未修改产品源码。构建时恢复过一次中断的下载，并调整了本轮浏览器脚本的选择器，见[中断处理](../operations/installation.md)。

## 结果

| 范围 | 观察结果 |
|---|---|
| SSO、Portal | 原生后台登录、LDAPS 查询、隔离邮箱验证码创建普通成员、门户登录与策略回执通过 |
| Compute | 三台逐个接入。两台存量机器的 4 个账号和 18 个文件校验通过。普通成员只可登录已授权的两台，免密 sudo 被拒 |
| Usage | MySQL 数据在系统盘。三路采集快照更新，成员能查看已关联两台机器的 CPU、内存和登录记录 |
| AI | 模型列表无 Key 返回 401、有效 Key 返回 200。模拟模型在额度不足时返回 403，分配额度后返回 200 并计费。测试渠道与额度已清理 |
| Ayakaleaf | 成员创建项目并生成 Git Token。换根前后 Git HEAD 一致。再次从网页编辑保存后，重新克隆可读到新内容 |
| BMC | 模拟 RADIUS PAP 客户端收到 Access-Reject，授权后收到 Access-Accept 和 Administrative-User，撤权后再次收到 Access-Reject |

## 证书轮换

在门户串行提交五项操作，检查七张内部证书前后指纹。MySQL CA、服务端和客户端成组轮换。内部 HTTPS 与 LDAPS、内部 JWT、OIDC 默认签名、内部根 CA 各执行一次。五项均完成，共 26 条回执。四台主机和新节点安装包的内部根摘要一致。

换根后用独立浏览器会话分别登录 ID、Portal、Usage、AI 和 Overleaf，复核四机目录查询、SSH 和 Git。备份已做可读性检查。整机恢复、等待旧公钥自然过期、异机 Web 分发、公网、真实模型、实体 BMC、沙箱编译均不在本次独立部署的验证范围内。

## 发布版本

[本轮历史清单](versions-before-operations.lock) 中的 Docs 指向独立部署开始时使用的文档。当前手册及辅助工具随后整理，下载工具与只读检查另行实测。

| 仓库 | 分支 | 完整提交链接 |
|---|---|---|
| Docs | main | [67dfb2af](https://github.com/adm-cube-infra/Docs/commit/67dfb2af837fedafa25b0639f9c22f58a15d87e9) |
| SSO | main | [48cdb74a](https://github.com/adm-cube-infra/SSO/commit/48cdb74a145541553230b0ea6e78a9edc169db82) |
| Portal | main | [1e83e062](https://github.com/adm-cube-infra/Portal/commit/1e83e062044e38921498c62291ae93e0c7b22b7d) |
| Compute | main | [120aae13](https://github.com/adm-cube-infra/Compute/commit/120aae1343cf812ca71c9107160d27e045e6aeb6) |
| Usage | cube-main | [7f4c0781](https://github.com/adm-cube-infra/Usage/commit/7f4c0781ab25de1c1f4c7fb8fc3d9d30dc8f8500) |
| AI | main | [1e705946](https://github.com/adm-cube-infra/AI/commit/1e705946cfe02b92c4c2311085cde17ac434f2f9) |
| BMC | main | [d3724b8a](https://github.com/adm-cube-infra/BMC/commit/d3724b8a9abe5e5cff0c0a01f713ecfca7a1a549) |
| Ayakaleaf | cube-server-pro | [122911c4](https://github.com/adm-cube-infra/Ayakaleaf/commit/122911c4730ac9022c2bad1e8f5ca1209ac554e6) |
