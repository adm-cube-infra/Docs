# 四节点内网部署手册

[在原目录升级](toolkit.md#在原目录升级) · [换 IP 操作手册](../operations/change-ip.md) · [部署导航](README.md) · [固定版本](versions.lock) · [逐项验收](../validation/checklist.md) · [对应的实测结果](../validation/operations.md)

这条路线适合在一台新管理机上建立 Cube ID，接管两台有本地账号的计算节点，再添加一台新节点。每节的组件链接固定到本轮发布版本，安装命令在链接的 Deploy.md 中。逐节操作，先核对当前服务，再接入下一个。已有平台升级请从[组件指南](../README.md#组件与部署指南)进入对应的更新章节。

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

本页组件链接指向当前候选版。AI、Usage、Ayakaleaf 可选[预构建镜像](ghcr.md)，镜像锁记录实际构建提交，源码锁还包含发布后补充的安装说明。历史图例及原四节点独立验收使用[上次提交清单](versions.previous.lock)。本次双架构验收使用[独立业务主机拓扑](../validation/mixed-architecture.md)。

## 1. 准备主机和解析

使用 Debian 13 amd64。表中的地址只作示例，资源为本次实验规格。构建工具可放在单独的机器上。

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

管理域名使用内部 CA 签发的证书，无需开放公网。生产环境使用内网 DNS，测试用 hosts。首次登记前按门户预告的完整 serverN 名称核对解析，后续换 IP 见[固定域名运行维护](../superadmin-guide/changes.md)。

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

若采用 [Toolkit 固定版本](https://github.com/adm-cube-infra/Toolkit/tree/9004f1a8fe9a32e930f8d8c02a70c3963463bb28)，按[统一部署指南](toolkit.md)操作。在 Docs 根目录执行 `bash deployment/tools/01-checkout.sh /root/cube-kit Toolkit` 可将该版本检出至 /root/cube-kit/Toolkit。下文为手工部署路径，勿在同一实例上交替安装。

[下载工具](tools/01-checkout.sh)按 [versions.lock](versions.lock) 获取七个组件的完整提交号并核验 HEAD，使用 detached HEAD。Docs 行仅记录验收时阅读的文档版本。组件指南中下载到上述已有目录的 git clone 行跳过，继续执行配置和构建步骤。独立构建机仍需准备源码，见第 7 节。

在每台计算节点执行下列命令，私下将输出分别保存到 M 的 /root/lab/inventory/c1、c2、c3。另存已有用户的 id、代表文件的 stat 和 sha256sum 结果，便于接入后复核。不要将清单提交到 Git。

```bash
cut -d: -f1,3 /etc/passwd /etc/group
```

在 M 检查清单。Portal 第 2 节另行收集 M 自身的账号。发现重名或预留组号冲突时，先核对原用途。

```bash
for n in c1 c2 c3; do test -s "/root/lab/inventory/$n" || echo "missing $n"; done
```

## 3. SSO

在 M 的同一 root 终端按 [SSO 第 1 至 3 节](https://github.com/adm-cube-infra/SSO/blob/5f1a375b9188bc88bcca3ca98225589a75140a43/Deploy.md) 依次写入 site、渲染配置、初始化数据库、安装登录主题、配置 LDAPS。断线后进入 /root/lab 并执行 `source ./site`，先检查已有文件和容器，避免重复生成密钥。

- 等待数据库迁移完成，用独立浏览器打开 https://id-demo.internal.example.org/if/admin/ ，确认 akadmin 登录后能进入原生管理后台。
- 使用指南给出的信任链与目录只读凭据做 LDAPS 查询，确认能读到 akadmin。若失败，检查 ID 名称、端口 636、内部 CA 及 LDAP 容器日志。
- 只需统一认证时可以在这里收尾。完整安装保留 /root/lab 下的文件，继续下一节。

## 4. Portal

在 M 按 [Portal 第 1 至 5 节及内部证书验收](https://github.com/adm-cube-infra/Portal/blob/9d30aca397e55bd847ba3dd02d4be7578dcbb568/Deploy.md) 完成安装。先配置 SMTP，隔离实验可选本机测试收件箱。确认第 2 节保留了所有现存账号和组号，再创建第一名成员。已有 SSSD 配置和本地账号数据库的机器先检查冲突。确认配置中的本地应急用户名与实际可登录的账号相符，不能直接套用示例用户名。

```bash
bash /root/Docs/deployment/tools/02-check.sh portal
systemctl show -p Result cube-roles cube-enroll
```

打开 https://portal-demo.internal.example.org/admin/ ，检查初始管理节点与 IAM。通过门户向测试邮箱发送验证码并创建普通成员。确认新 UID 未占用原账号，等待策略显示已生效。用新会话登录成员个人中心。接下来各模块都可独立选择。

## 5. Compute

按 [Compute 第 1、2 节](https://github.com/adm-cube-infra/Compute/blob/cb0109c1721c0683965eb1027d47ba83582d2640/Deploy.md) 在 M 渲染模板、发布安装器。然后对每台节点完整执行第 3 节，一次接入一台。

1. 超级管理员进入 **授权管理 → 计算节点接入**，填写名称和内网 IP。将页面给出的命令复制到对应机器，用 root 运行并按提示输入令牌。
2. 在该机执行 `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`，与门户核对后确认启用。取消接入只撤销 IAM 记录。
3. 从 Docs 目录将只读检查传到该节点执行，例如 `ssh root@192.0.2.11 bash -s -- compute < deployment/tools/02-check.sh`。保留应急会话，检查原账号登录及文件归属。
4. 普通成员先测拒绝，再只授予 C1、C2 的 SSH 权限。两台应能登录且不能免密 sudo，C3 继续拒绝。用独立连接测试，避免复用已建立的 SSH 会话。

![在门户填写节点名称与内网地址](images/enroll.png)

## 6. Usage

Web 站点统一先在 **应用管理** 登记内网 HTTPS 地址，将 **接入配置** 中完整 JSON 保存在 M 的对应路径，目录 0700、文件 0600。部署接收端和业务服务后，在门户启用实例，等待回执再授权。每个实例单独生成配置。

| 实例 | 接入配置 | 同机接收端端口 |
|---|---|---|
| Usage | /root/lab/usage/access.json | 9446 |
| AI | /root/lab/ai/access.json | 9444 |
| Overleaf | /root/lab/ov/access.json | 9445 |

![登记台账应用并选择计算节点范围](images/web.png)

按 [Usage 第 1 至 6 节](https://github.com/adm-cube-infra/Usage/blob/99a38066f9d6f9880ce179f03b8919ec4e96a5c7/Deploy.md) 操作。使用 cube-main。登记时选所需节点，勾选全部计算节点会覆盖后续新增节点。

1. 在 M 初始化数据库和 Web，运行 `bash /root/Docs/deployment/tools/02-check.sh usage`，核对 MySQL 实际卷及挂载盘。参考路径为 /var/lib/adm-accounting/mysql。
2. 已有节点时填写实际节点 ID、地址和预留组号。逐台交换采集公钥和独立凭据，配置转发和采集服务。没有节点时按指南空载启动，跳过空清单生成。
3. 重设本地管理密码，验证域名访问。成员登录计算节点产生实际活动后，核对采集快照、节点和 UID。需要共享既有用量时，在门户按节点核实归属后关联。对比个人汇总和明细。

## 7. AI 与 Ayakaleaf
验收存量 Overleaf 账号时，请在首次启动前阅读[隔离环境演练](../validation/overleaf-lab.md)。常规新装无需此步骤。

独立构建机可先克隆当前 Docs 并执行以下命令。以下示例从构建机上 Docs 的父目录开始。在两个组件的独立构建代码块中，将创建 repo 的 git clone 行分别替换为 `git clone --no-local "$CUBE_BUILD/AI" repo` 和 `git clone --no-local "$CUBE_BUILD/Ayakaleaf" repo`。其余归档、构建、传输和镜像校验按对应指南执行。

```bash
export CUBE_BUILD="$HOME/cube-build-src"
bash Docs/deployment/tools/01-checkout.sh "$CUBE_BUILD" AI Ayakaleaf
```

**AI** 按 [AI 第 1 至 3 节](https://github.com/adm-cube-infra/AI/blob/ce470bd08df16650de844a034446fe30d13f7578/Deploy.md) 登记实例并安装接收端。第 2 节选择一种构建方式。本次使用方式二交叉编译 amd64，回 M 后核对镜像与源码提交。完成首次初始化、独立恢复管理员和身份关联服务，再启用和授权。成员生成测试 Key，对 /v1/models 分别验证匿名 401 和持 Key 200。模型调用还需要可用渠道和额度。

**Ayakaleaf** 按 [Ayakaleaf 方式一](https://github.com/adm-cube-infra/Ayakaleaf/blob/e0517a28877c3e9be180a8122e04cf3b7aa1bf5a/Deploy.md) 从 cube-server-pro 构建 Web 和 Git Bridge。准备指南指定的上游运行环境和前端工具链。配置实例、MongoDB、Redis、Web、Git Bridge 与身份关联服务。启用授权后用成员创建项目，保存一段可辨认的注释，生成 Git Token，按页面地址克隆并核对文件。独立验收编译服务时另做 PDF 编译测试。

## 8. BMC

在 M 按 [BMC 部署说明](https://github.com/adm-cube-infra/BMC/blob/1896e16218c9a9206a2046c9fe57628d57abce11/Deploy.md) 配置并安装服务。先保留设备的本地管理员。空配置时无 RADIUS 监听。通过门户登记设备的真实源 IP，再把生成的服务器地址、端口和共享密钥填入设备。回门户确认启用，首台设备待确认期间会拒绝登录。仅在可信管理网内使用，核对 UDP 1812 来源限制。

在隔离环境可用装有 freeradius-utils 的节点模拟客户端，按[设备接入指南](../superadmin-guide/bmc-integration.md)验证普通成员被拒、授权管理员后通过、撤销后再次被拒。模拟测试不能证明实体设备 KVM 和虚拟介质可用。

## 9. 轮换与交接

先按[验收清单](../validation/checklist.md)记录基线、备份并确认应急登录。需要验证轮换时，在隔离环境由超级管理员进入 **授权管理 → 证书管理**。依次验证 MySQL 证书组、内部 HTTPS 与 LDAPS、内部 JWT、OIDC 默认签名及内部根 CA。每次等上一项完成后再继续。根 CA 会连带重签内部服务证书。异机 Web 先完成[一次性接入](../superadmin-guide/certificates.md)。

![轮换完成后展开验证与分发回执](images/receipt.png)

在 M 和各节点运行 [02-check.sh](tools/02-check.sh) 的 trust 模式，对照内部根摘要。M 有安装包时还会打印包内根证书的摘要。逐个站点用新会话重新登录，复查目录、SSH、Git 和个人报表。另行保管凭据和恢复材料。截图中的地址与实例标识使用演示值。

账号、凭据和地址变更详见[运维说明](../superadmin-guide/changes.md)。
