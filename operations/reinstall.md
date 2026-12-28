# 手动冷备与系统重装

[Toolkit 操作命令](https://github.com/adm-cube-infra/Toolkit/blob/main/Recovery.md) · [管理端清单](https://github.com/adm-cube-infra/Toolkit/blob/main/management-recovery.md) · [业务与节点清单](https://github.com/adm-cube-infra/Toolkit/blob/main/web-compute-recovery.md)

适用于 RC4 起采用独立 Toolkit 目录安装的站点。按同一架构、同一发行提交、相同主机名、IP 和域名恢复。更换 IP 另见[地址调整](change-ip.md)。

## 备份窗口

停止人员登录、作业、业务写入和管理变更，等接入和授权任务结束。先停所有计算节点，再停业务，最后停管理端。全部停妥后在每个实例目录逐个运行 `bin/backup`。检查返回码与生成的归档，保留完整文件名。将归档、原部署提交和校验清单一起转存到受控的独立加密存储。不要把不同时间点的策略、账号和业务数据混合使用。

| 主机举例 | 需分别备份的实例 | 另外保管 |
| --- | --- | --- |
| 管理机 M | 管理端一份，含 SSO、门户、受管 RADIUS 配置。若同机有 AI，再备份 AI 一份 | HTTPS 证书与私钥、外部 SMTP 和 Cloudflare 凭据、设备侧配置、外部模型服务 |
| 业务机 W | Usage 一份，Overleaf 一份 | HTTPS 证书与私钥、外置文件服务及部署方自行添加的卷 |
| C1、C2 | 两个 Compute 各一份，包含各自的受管配置与采集状态 | 系统用户、原 UID/GID、占位账号、家目录和科研数据盘 |

Overleaf 自 RC8 起由外层 Toolkit 备份完整的 `data/ayakaleaf-toolkit/`，包括内层工具、配置和数据。自身维护的外部卷仍需单独保管。恢复前准备好原发行提交和镜像，仅有归档无法保证已下架的旧版本仍可下载。

`bin/up` 不会自动生成冷备份。运行中单独执行 `bin/backup` 会临时停服并尝试恢复运行，整套维护时请先显式执行 `bin/stop`。保留原机继续运行时，备份完毕按管理端、业务、计算的顺序执行 `bin/start`。

## 恢复核对表

- [ ] 原机离线。干净系统已配置网络、时钟、外部凭据和本地应急登录。每份归档有独立的空 Toolkit，切到原提交，未运行初始化。恢复目录可以改变。
- [ ] 在管理端执行 `bin/restore --check` 和 `bin/restore`，两条命令均附带归档路径。核对 UUID 后执行 `bin/up`。复核策略版本、证书和原管理员登录。
- [ ] 若主机密钥更换，从可信控制台逐台核对新公钥，再按 Toolkit 清单在管理端执行 `bin/rekey-hosts`。注意同一 IP 上的多个实例。更新客户端保存的信任记录。
- [ ] 每个业务实例分别预检、恢复、启动。验证 AI 原有 Key、余额与计费，台账历史和授权，Overleaf 的原工程、分享、协作、Git 访问。
- [ ] 各计算节点分别预检、恢复、启动。复核原登录权限、拒绝项、sudo、旧任务状态、采集上报和新数据。停机前运行的进程不会随恢复自动复活。
- [ ] 原凭据的撤销状态、RADIUS 管理员及无权限对照、节点策略回执全部核对后再开放业务。恢复失败保留现场，切勿同时在线运行同一身份的两个副本。
