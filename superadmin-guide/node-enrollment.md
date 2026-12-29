# 在门户接入计算节点

[文档导航](../README.md) · [Compute 部署指南](https://github.com/adm-cube-infra/Compute/blob/main/Deploy.md) · [权限表](../admin-guide/iam-permissions.md)

Portal 在管理机内置管理节点身份。计算节点按需逐台登记，无需在初始配置中预填节点，也不要求先安装 Usage 或 BMC。已有服务器和新机器使用同一套接入流程。

## 接入前

- 使用 Toolkit 时先确认管理端已完成部署。手动安装时在管理机按 Compute 部署指南准备并发布接入包。核对管理地址、注册网段、LDAP、SSH 和本地恢复账号。当前安装包即使只用内网也需要准备目标架构的 cloudflared。
- 先为自选的完整域名配置单一内网 A 记录，在管理机核对解析与登记 IP 一致。目标节点准备固定地址、时间同步、DNS、可信证书、软件源和 SSH。参考环境为 Debian 13 AMD64 或 ARM64。节点应能访问管理机的 SSH、HTTPS 和 LDAPS，参考端口分别为 22、443、636。管理机也应能访问节点 SSH。
- 存量主机先清点本地账号、UID/GID、主目录、附加组、定时任务和在跑作业。创建 Cube ID 前先把永久保留的名称和占用编号纳入管理机清单。待同名关联的账号和独立同名主组仅预留编号。登记节点不会自动关联同名账号。
- 保留本地应急账号和独立控制台，另开一条连接确认可登录。发现已有 SSSD、passwd.db、group.db 或冲突的 SSH、sudo 配置时，先核对来源及备份。不要直接覆盖已有认证链路。

### 从镜像克隆的新主机

在登记前为每台克隆机生成独立的 machine-id 和 SSH 主机密钥，重启后从可信控制台核对指纹。已有服务器接入时保留原主机身份。登记后若发现指纹变化，暂停接入并确认是否发生重装、地址复用或机器替换。

## 一次只接入一台

1. 超级管理员打开**授权管理 → 应用管理 → 计算节点接入**，填写节点名称和自选内网完整域名，核对管理机解析出的唯一 IPv4。外网 SSH 可指定同一 Cloudflare 区域内的另一个域名，也可等开通时填写。登记并签发一次性令牌。令牌有效期 20 分钟，使用时核对登记来源。
2. 按[Toolkit 节点接入](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/compute.md)或[手动部署指南](https://github.com/adm-cube-infra/Compute/blob/main/Deploy.md)在目标机操作。不要把令牌放在脚本、命令行参数或截图中。
3. 在节点本地执行 `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`，与门户显示的主机指纹对照。身份不符时停止确认。
4. 等待安装和核验完成。待确认时仍占用接入名额，检查节点信息后选择“确认启用”，等待[策略已生效](../admin-guide/push.md)再接入下一台。
5. 用 `systemctl is-active ssh sssd cube-agent cube-sessions.timer` 检查基础服务。分别确认应急入口、原本地账号、文件归属、存量任务和 Cube ID 登录。只授予 SSH 的普通成员不应获得完整 sudo。

## 取消与恢复

确认启用前使用“取消本次接入”。IAM 作废本次令牌及相关凭据，撤销管理端为本次接入创建的授权。已认领的节点需等待清理完成，出现“撤销待重试”时按页面重试。取消无需目标机在线。

**取消只处理 IAM 侧。** 已执行的节点安装程序、文件、软件包和本地服务可能仍在。再次接入前核对安装进度、节点备份 `/root/lab/pre-cache/before.tgz` 和管理机 `journalctl -u cube-enroll`。已启用的节点走维护、停用或解除流程。

## 外网 SSH

超级管理员在节点上开通外网 SSH，等入口发布后，再按策略给成员授予该节点的登录和外网资格。内网使用 22。外网由 Tunnel 连接节点的 `127.0.0.1:2222`，无需将 2222 暴露到校园网。

```sshconfig
Host compute-remote
    HostName compute.example.org
    User your-cube-username
    ProxyCommand cloudflared access ssh --hostname %h
```

将示例替换为个人中心的外网域名和用户名。命令行与 VS Code Remote SSH 都可使用这个别名。Access 登录和节点 SSH 认证分别执行，不能据此认定二者一定是同一人。

外网 sshd 接受本节点外网组或手工维护的 `cube-local-external` 组。独立账号只由节点 root 在本机维护。撤下外网入口保留内网服务。需要台账时再按[采集接入说明](../operations/usage-cluster.md)单独部署。

## 维护与退役

组件升级或凭据轮换前保留本地恢复通道。维护或停用前通知成员保存任务，检查撤权清理策略。退役时分别核对外网入口、在途任务、身份关联、台账历史和本地文件。保留原节点编号对应的历史，避免把同名新主机误当成原设备。

### 换址与重新接入

同一主机更换内网 IP 时保留登记和 SSH 主机密钥。更新网卡及 DNS 后检查地址服务及策略回执。不要为换 IP 重新登记。开发环境使用 hosts，需清除或更新旧地址记录。

当前版本为节点生成实例 UUID，但授权和台账仍使用内部节点编号。重新签发原登记的令牌会继续使用原身份。不要将原登记交给另一台机器或视为一台全新节点。新主机使用新登记、新编号和未占用的地址。保留旧节点数据，检查旧凭据、采集队列和绑定。删除重进和业务库按 UUID 完整隔离见[下一轮待办](../TODO.md)。
