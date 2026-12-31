# 四节点拓扑和联合验收

[部署入口](README.md) · [手动部署指南](../README.md#组件与部署指南) · [权限矩阵](../admin-guide/iam-permissions.md) · [验收清单](../validation/checklist.md)

此示例按手动部署的参考拓扑组织检查。业务服务与管理端同机，C1、C2 有存量账号，C3 为新节点。若使用 M、W、C1、C2 的独立业务机拓扑，参阅[Toolkit 统一部署](https://github.com/adm-cube-infra/Toolkit/blob/main/Deploy.md)及 [RC8 验收结果](../validation/rc8.md)。手工布局的路径和检查脚本不能直接用于 Toolkit 实例。

```mermaid
flowchart TD
  S[SSO 登录和 LDAPS] --> P[同机 Portal]
  P --> C[Compute 逐台登记]
  P --> U[Usage]
  P --> A[AI]
  P --> O[Ayakaleaf 和 Git Bridge]
  P --> B[BMC]
  C -.可选采集.-> U
```

## 1. 准备主机和解析

本手工部署示例使用 Debian 13 AMD64，表中的地址和资源按实际环境调整。构建工具可放在单独的机器上。

| 主机 | 示例地址 | 规格 | 安装前检查 |
|---|---|---|---|
| M | 192.0.2.10 | 4 核 8 GiB | 新管理机，预留系统盘空间给数据库、镜像和备份 |
| C1、C2 | 192.0.2.11、192.0.2.12 | 各 2 核 4 GiB | 保留本地账号、主目录、任务和应急登录 |
| C3 | 192.0.2.13 | 2 核 4 GiB | 新计算节点，演示时兼作模拟 RADIUS 客户端 |

1. 核对时间同步、软件源、主机名、控制台登录和 SSH 主机指纹。新克隆机应各有独立的 machine-id 和主机密钥。既有机器保留原身份。
2. 将下列示例替换为本站名称，在 M、计算节点及浏览器所在机器上配置内网 DNS 或 hosts。让各站点的容器也能解析认证域名。检查代理排除本机、管理网和内网域名。
3. 为五个 Web 名称准备浏览器信任的完整证书链和私钥。在 M 建立权限 0700 的 /root/lab，存为 web.crt 与 web.key，私钥权限 0600。内部目录证书由 SSO 生成。

```text
192.0.2.10 id-demo.internal.example.org portal-demo.internal.example.org management-demo.internal.example.org
192.0.2.10 usage-demo.internal.example.org ai-demo.internal.example.org overleaf-demo.internal.example.org
192.0.2.11 server1-demo.internal.example.org
192.0.2.12 server2-demo.internal.example.org
192.0.2.13 server3-demo.internal.example.org
```

管理域名使用内部 CA 签发的证书，无需开放公网。生产环境使用内网 DNS，测试用 hosts。首次登记前按自选的节点域名核对解析，后续换 IP 见[固定域名运行维护](../superadmin-guide/changes.md)。

在 M 设定的 site 文件中保持 M、LAN、IN、OUT、SUFFIX 一致。上述例子分别使用 192.0.2.10、192.0.2.0/24、internal.example.org、external.example.org、-demo。纯内网部署保留不同的外网占位域名，跳过 Cloudflare 章节。

## 2. 固定源码并盘点存量账号

在 M 安装 Git 和 CA 证书。把本仓库放到 /root/Docs，在 Bash 中执行以下命令。工具要求目标目录尚不存在，失败会保留已下载的文件。遇到中断先查明失败组件，可指定组件名下载到另一个新目录。

```bash
cd /root
git clone https://github.com/adm-cube-infra/Docs.git Docs
install -d -m700 /root/lab /root/lab/inventory
bash Docs/deployment/tools/01-checkout.sh /root/lab/src
bash Docs/deployment/tools/02-check.sh before
```

[下载工具](tools/01-checkout.sh)按 [versions.lock](versions.lock) 获取当前候选版锁定的七个组件，核验 HEAD 后处于分离状态。若已用此工具获取代码，各组件手册中指向同一目录的克隆命令无需重复执行。预构建镜像以[当前镜像锁](images.lock)为准，源码提交内的旧版示例可能引用已清理的镜像。

在每台计算节点执行下列命令，私下将输出分别保存到 M 的 /root/lab/inventory/c1、c2、c3。另存已有用户的 id、代表文件的 stat 和 sha256sum 结果，便于接入后复核。不要将清单提交到 Git。

```bash
cut -d: -f1,3 /etc/passwd /etc/group
```

在 M 检查清单。Portal 第 2 节另行收集 M 自身的账号。发现重名或预留组号冲突时，先核对原用途。

```bash
for n in c1 c2 c3; do test -s "/root/lab/inventory/$n" || echo "missing $n"; done
```

## 3. 统一认证和门户

M 上先完成 [SSO 手动安装](https://github.com/adm-cube-infra/SSO/blob/main/Deploy.md)，核对浏览器登录、目录查询和证书信任。仅部署 SSO 时在此结束。完整平台随后在 M 按 [Portal 手册](https://github.com/adm-cube-infra/Portal/blob/main/Deploy.md) 安装，核对管理机与各节点的 UID、GID 清单和应急账号。

```bash
bash /root/Docs/deployment/tools/02-check.sh portal
systemctl show -p Result cube-roles cube-enroll
```

打开 https://portal-demo.internal.example.org/admin/ ，检查初始管理节点与 IAM。核对测试邮箱后在门户创建普通成员，改邮箱时再验证新地址。确认新 UID 未占用原账号，等待策略显示已生效。用新会话登录成员个人中心。接下来各模块都可独立选择。

## 4. 计算节点与台账

按 [Compute 手册](https://github.com/adm-cube-infra/Compute/blob/main/Deploy.md) 逐台安装，再按[节点管理](../superadmin-guide/node-enrollment.md)核对主机指纹、策略回执和原有文件归属。

1. 从 Docs 目录将只读检查传到该节点执行，例如 `ssh root@192.0.2.11 bash -s -- compute < deployment/tools/02-check.sh`。保留应急会话，检查原账号登录及文件归属。
2. 普通成员先测拒绝，再只授予 C1、C2 的 SSH 权限。两台应能登录且不能免密 sudo，C3 继续拒绝。用独立连接测试，避免复用已建立的 SSH 会话。

当前版本填写节点名称和完整内网域名，管理机负责解析。图中的旧版 IP 字段已取消。

![早期登记界面示例](images/enroll.png)

按 [Usage 手册](https://github.com/adm-cube-infra/Usage/blob/cube-main/Deploy.md) 接入台账，核对 MySQL 挂载与节点来源。成员在授权节点产生实际活动后，确认采集快照更新、个人明细与集群汇总一致。历史用量按[身份关联指南](../superadmin-guide/identity-mapping.md)确认归属。

![登记台账应用并选择计算节点范围](images/web.png)

## 5. Web 服务与设备

| 服务 | 跨组件验证 |
|---|---|
| [Cube AI](https://github.com/adm-cube-infra/AI/blob/main/Deploy.md) | 统一登录、独立恢复账号和 API Key。已配置渠道时再验证模型调用、限流与计费。 |
| [Overleaf](https://github.com/adm-cube-infra/Ayakaleaf/blob/cube-server-pro/Deploy.md) | 迁移前后对照工程所有者、分享与协作，复核 PDF 和 Git 访问。 |
| [BMC](https://github.com/adm-cube-infra/BMC/blob/main/Deploy.md) | 以 C3 模拟 RADIUS 客户端时，分别记录授权和拒绝。实体设备的 KVM 及虚拟介质单独确认。 |

## 6. 轮换与交接

先按[验收清单](../validation/checklist.md)记录基线、备份并确认应急登录。需要验证轮换时，在隔离环境由超级管理员进入 **授权管理 → 证书管理**。依次验证 MySQL 证书组、内部 HTTPS 与 LDAPS、内部 JWT、OIDC 默认签名及内部根 CA。每次等上一项完成后再继续。根 CA 会连带重签内部服务证书。异机 Web 先完成[一次性接入](../superadmin-guide/certificates.md)。

![轮换完成后展开验证与分发回执](images/receipt.png)

在 M 和各节点运行 [02-check.sh](tools/02-check.sh) 的 trust 模式，对照内部根摘要。M 有安装包时还会打印包内根证书的摘要。逐个站点用新会话重新登录，复查目录、SSH、Git 和个人报表。另行保管凭据和恢复材料。截图中的地址与实例标识使用演示值。

账号、凭据和地址变更详见[运维说明](../superadmin-guide/changes.md)。
