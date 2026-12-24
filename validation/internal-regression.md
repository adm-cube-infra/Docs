# 四节点内网部署回归 · 2026-12-24

[文档导航](../README.md) · [身份关联](../superadmin-guide/identity-mapping.md) · [计算节点](../superadmin-guide/node-enrollment.md)

从 Debian 13 母版重建四台虚拟机。管理节点运行 SSO、Portal、Usage、AI 和 Overleaf。C1、C2 在接入前放置存量账号，C3 为空白节点。使用工作区代码，Usage 基于 `cube-main`，Ayakaleaf 基于 `cube-server-pro`。两轮均使用发布前的本地工作区源码。验收后已移除四台虚拟机及临时克隆源，保留 Debian 13 母版。下文为历史测试结果。

复现最新一轮从 Git 独立安装的过程，请查看[四节点手册](../deployment/four-nodes.md)和[对应版本](git-install.md#发布版本)。

## 两轮部署

| 轮次 | 结果 |
|---|---|
| clean1 | 完成部署与回归，最终策略版本 18。修正测试脚本切换工作目录后的 SSH 凭据路径、内网网段替换和构建客户端代理设置。随后销毁四台测试机 |
| clean2 | 重新完整克隆、初始化、构建和部署。未现场修改代码、配置或补跑失败的部署步骤。最终策略版本 17，三个站点回执一致 |

两轮均重新生成数据库和站点配置，从源码构建业务镜像，使用上游基础镜像和本地依赖缓存。AI 和 Overleaf 从当前提交导出构建树。Usage、Portal 等组件包含本地改动。两轮策略版本分别从 1 开始，操作顺序及授权提交次数不同。

启动后先核对主机 MAC，重新生成 machine-id 及 SSH 主机密钥，重启并核验后再部署。两轮共 8 个不同的 machine-id 和 8 个不同的 Ed25519 主机密钥指纹。

## 验收环境

| 节点 | 配置 | 验收时状态 |
|---|---|---|
| M | 4 核 / 8 GiB | 13 个运行容器，未配置实体设备的 BMC 容器待启动 |
| C1、C2 | 各 2 核 / 4 GiB | 模拟已有服务器，C2 迁移模拟账号 legacy2 |
| C3 | 2 核 / 4 GiB | 空白节点接入 |

测试使用临时内网解析、实验 CA、短期 LDAPS 证书和隔离收件箱。未配置公网 DNS、Tunnel 或 Access。复测时重新分配地址、主机名、证书和账号，按[组件指南](../README.md)部署。

## 复测路径与结果

| 操作 | 实测结果 |
|---|---|
| 单独启动 SSO，再安装门户 | 浏览器可登录，LDAPS 能查询 akadmin。通过邮箱验证码创建 reg-lin |
| 先启用 Usage，再逐个接入计算节点 | 三台均产生实时快照。全局管理员可见三台。授予普通成员 C1、C2 管理权后仅可管理两台 |
| 缩小 Usage 范围至 C1，再恢复全部 | C2 的报表和监控从 200 变为 403，关联面板仅剩 C1 记录入口。恢复范围后 C2 管理权未恢复 |
| 分别冻结和重新关联 AI、Overleaf、Usage | 三站均完成操作。AI 和 Overleaf 旧会话返回登录页。Overleaf 原项目仍在，新建 Git Token 可读取 HEAD，再冻结和关联后旧令牌均被拒 |
| 通过 AI 网页生成临时密钥 | 调用 `/v1/models` 返回 200，解除并冻结后为 401，重新关联后旧密钥仍为 401 |
| 测试 SSH 分权 | C1 可用受限运维列出软件包，不能免密运行任意 id 命令。C2 初始拒绝，C3 允许 SSH 且无免密 sudo |
| 上传公钥、退出单条连接、撤销公钥并断连 | C1 单条连接和 C3 公钥连接分别关闭，两条 sleep 任务均已消失。撤销后旧密钥不能重连 |
| 禁用并重新启用普通账号 | C1 密码会话断开且不能新登录，三站原会话失效。重新启用后原 SSH 权限仍在 |
| 将 legacy2 关联到 reg-lin | 单独关联不授予登录权。再授权 C2 后登录 UID/GID 均为 1502，原主目录和文件属主不变，保留锁定占位账号。C1 仍使用 UID 22000 |
| 仅共享 C2 的历史身份记录 | 个人报表只显示 legacy2 的 UID 1502 记录，未自动合并同 UID 的另一段待复核记录 |

验收结束时策略版本为 17，门户显示已生效，三个站点回执一致。四台机器均无失败的 systemd 单元。SSO、Portal、Compute、BMC、Usage 分别通过 6、30、6、8、45 项单元测试。

第二轮 13 个运行容器的 Docker RestartCount 均为 0。Nginx 配置校验通过，三台采集节点持续更新快照。超级管理员在 Usage、Overleaf、AI 分别可见全局管理、Admin 和系统设置入口。

第二轮打开历史记录列表后，C2 新增了同一 UID 的另一段身份记录。门户在预览时返回 HTTP 400，提示身份资料已变化。按提示刷新并核对新旧记录后，仅关联 legacy2，个人报表验证通过。此项是并发变更保护，未重启服务、修改策略数据或调整代码。

## 已验证的前序修正与测试边界

- 补充 LDAPS 严格证书校验说明，调整门户清理定时器的安装顺序。AI 主服务就绪后再启动关联容器。
- 修正尚无普通成员时策略版本未刷新导致的首次创建冲突。重新打开应用管理时清空旧操作，重新签发节点令牌时隐藏旧令牌。
- 每类网页应用各部署一个实例。未覆盖同类多实例并行、跨实例故障接管、整机恢复、外网、实体 BMC、物理 GPU、付费模型推理和 Overleaf 沙箱编译。

## 发布版本

以下为验收后签名推送的版本，包含部署说明和 README 更新。复现时使用对应仓库的固定提交。组织主页仅用于导航。

| 仓库 | 分支 | 已核对的提交 |
|---|---|---|
| Usage | `cube-main` | [7f4c0781ab](https://github.com/adm-cube-infra/Usage/commit/7f4c0781ab25de1c1f4c7fb8fc3d9d30dc8f8500) |
| Portal | `main` | [5b4bd6f060](https://github.com/adm-cube-infra/Portal/commit/5b4bd6f060733344bc82b05ae51b44180d005bc3) |
| SSO | `main` | [3dc6b9801c](https://github.com/adm-cube-infra/SSO/commit/3dc6b9801ca841636d67e217994947a6d804258a) |
| Compute | `main` | [120aae1343](https://github.com/adm-cube-infra/Compute/commit/120aae1343cf812ca71c9107160d27e045e6aeb6) |
| BMC | `main` | [d3724b8a9a](https://github.com/adm-cube-infra/BMC/commit/d3724b8a9abe5e5cff0c0a01f713ecfca7a1a549) |
| AI | `main` | [1e705946cf](https://github.com/adm-cube-infra/AI/commit/1e705946cfe02b92c4c2311085cde17ac434f2f9) |
| Ayakaleaf | `cube-server-pro` | [122911c473](https://github.com/adm-cube-infra/Ayakaleaf/commit/122911c4730ac9022c2bad1e8f5ca1209ac554e6) |
| .github | `main` | [09074739b5](https://github.com/adm-cube-infra/.github/commit/09074739b5bb1702b8bb69faff749eed5db60919) |
