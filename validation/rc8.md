# RC8 · ARM64 四机内网验收

[文档导航](../README.md) · [部署指南](https://github.com/adm-cube-infra/Toolkit/blob/main/Deploy.md) · [当时的版本清单](https://github.com/adm-cube-infra/Docs/blob/d147329bb53032eb0790916ce4e426098ac5af69/deployment/versions.lock)

从 Debian 13 ARM64 母版重新完整克隆四台虚拟机，分别更新 machine-id 和 SSH 主机密钥。管理机部署门户、认证和 RADIUS，业务机部署 Usage、AI 和 Overleaf，另两台计算节点保留原有本地账号。使用内网解析和隔离收件箱。六份 Cube Toolkit 均来自提交 `11e4b3c`，内层 Ayakaleaf-toolkit 锁定 `a88cbd9`。本轮只覆盖内网。

| 验收项 | 观察结果 |
|---|---|
| 门户与认证 | 浏览器登录、邮箱验证码、创建普通用户和策略下发通过。最终策略版本 18 已生效。 |
| 计算节点 | 逐台登记和启用。仅授予 C1 时，普通账号能登录 C1，C2 拒绝。增授 C2 后两端 UID 相同。原有本地用户和组记录未变，sshd 和 sudoers 检查通过。 |
| Usage | Cube ID 全局管理员可管理两台节点。两端执行 bin/collect 后均看到新快照，数据库和队列正常。无 GPU 的虚拟机显示 N/A。 |
| AI | 通过网页完成初始化，Cube ID 登录进入仪表盘。未配置模型上游，未测推理。 |
| Overleaf | 本地应急管理员与 Cube ID 管理员来源区分正确。普通用户未授权时被拒绝，授予访问后能进入工程列表，无管理入口。 |
| BMC | 业务机作为模拟 RADIUS 客户端。同一用户依次收到 Access-Reject、Access-Accept 和撤权后的 Access-Reject。未连接实体设备。 |

## Overleaf 和运维检查

- 核对内层工具提交及启动脚本，五个容器运行。MongoDB、Redis、Git Bridge 和站点数据位于内层 data 目录。网页引用同站 /logo，HTTP/2 返回 200，内容与原 PNG 一致。
- 在编辑器创建工程并编译出一页 PDF。外层 bin/backup 生成约 206 MiB 的归档，SHA-256 与文件名一致。服务自动启动后，打开原链接需要重新点击 Cube ID 登录，随后返回同一工程，源码及 PDF 可见。此项验证冷备与重启，未在这四台新机上另做异机还原。
- 六份工具的 bin/status 均通过，bin/plan 均未发现版本或配置变化。普通网页操作使用桌面浅色浏览器。
- 安装采集器时，直连 GitHub 获取 Usage 源码出现 TLS 中断。为两台节点的 bin/collect 补齐部署时相同的代理和内网直连设置后成功。需要代理的环境请在执行采集器安装时也保留这些环境变量。
