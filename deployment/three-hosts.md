# 一台新管理机与两台存量计算节点的切换手册

[三机演练结果](../validation/rc14-three-hosts.md) · [四机分布式方案](four-nodes.md) · [身份关联](../superadmin-guide/identity-mapping.md) · [现场检查](../TODO.md)

目标是在一个维护窗口统一开放。可提前装好 M、准备账号和下载镜像。两台原计算机保留系统、主机密钥和用户数据。旧论文站从 C1 冷迁到 M。全程只有一套论文站接受写入。

| 位置 | 目录 | 内容 |
|---|---|---|
| M | /root/cube-management | SSO、门户、管理节点登录和 RADIUS |
| M | /root/cube-usage、/root/cube-ai、/root/cube-overleaf | 三份独立 Toolkit。Nginx 按域名分发 |
| C1、C2 | 各自 /root/cube-compute | 原机接入，按节点绑定账号和采集 |
| 两台物理 BMC | 设备管理页面 | 分别登记，保留本地管理员 |

## 一、设备到货前与版本复核

RC14 是上一轮演练基线。以下命令以 RC16 为例。到货后先选定仍可获取的签名版本，各目录使用同一版本。不要在窗口中途切到 latest。将旧版与拟用版本的提交、三个锁文件、安装手册和迁入条件存入私有工单。若标签已撤下，用已保存的可信基线比对，不能假定旧镜像可重新下载。

| 发生变化 | 开放前复测 |
|---|---|
| Toolkit、数据库、基础镜像 | 全新安装、挂载归属、启动、备份与恢复材料可读性 |
| SSO、Portal、Compute | 真实邮件、登录回跳、同名冲突、不同 UID 关联、授权及拒绝 |
| Ayakaleaf、内层工具、Git Bridge、旧站本身 | 用隔离副本重做迁入，核对版本、容器编译、角色、协作、Git 和旧凭据 |
| AI、Usage | 绑定器构建、模型调用、计费、节点采集、历史归属 |
| BMC、Access、代理 | 双角色、无权拒绝、连接器单侧切换、实际 KVM 重连 |

- [ ] 记录维护人、开始时间、最晚回退时间、决定人、独立备份位置和上次恢复检查。核对旧 DNS A/AAAA、TTL、Tunnel 路由、Access 策略、证书分发和本地应急入口。
- [ ] 盘点每台原机的用户、UID/GID、附加组、目录及挂载、作业、SSH 指纹、PAM、SSSD、sudo 和采集器。对用户文件和系统状态做可恢复备份。另备旧站、外部存储、编译镜像与虚拟机。保留各机控制台。
- [ ] 为每人列出 Cube ID、节点和旧登录名、论文站账号及原角色、台账来源和时间范围。逐人确认归属。保留设备和站点的独立应急账号。未确认的映射暂缓，避免提前登录生成重复账号。
- [ ] 按[主机准备](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/preparation.md)确认固定 IPv4、接入网段、双向路由、域名、证书和容量。为旧站冷备、筛选副本、迁入数据及镜像分别留空间。旧站域名切换前可在 M 和验收客户端临时指定解析，其他人仍走旧入口。核查 IPv6 和备用入口。

## 二、提前搭好 M

在目标机分别准备上表每个目录。每次使用空目录，以下示例只初始化管理实例。先按所选版本的准备手册安装依赖。

```bash
set -e
umask 077
dir=/root/cube-management
git clone https://github.com/adm-cube-infra/Toolkit.git "$dir"
cd "$dir"
bin/select-version v0.1.0-rc.16
bin/version
git rev-parse HEAD
sha256sum versions.lock images.lock database.lock
```

1. 仅 M 管理目录执行 `bin/init`。编辑生成的 config.yaml，保留实例 UUID，核对管理地址、域名、接入网段、证书路径、正式 SMTP 和应急用户。需要 BMC 时首装就启用 bmc，UDP 1812 只向登记设备开放。依据[管理机首装](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/management.md)执行 `bin/check && bin/prepare && bin/up && bin/status`。检查 Nginx、SSO、LDAP、门户与新 SSH 会话。
2. 用 akadmin 首登，轮换并封存强密码。给本人实名账号授予超级管理员，另开浏览器确认可管理。通过实际邮件建号，先做授权预览。人员开放前限制管理以外的访问。
3. 超级管理员逐个登记 Usage、AI。每次将该实例的 YAML 安全放到对应目录，权限 0600。执行 `bin/check && bin/up && bin/status`，比对 UUID、地址和主机指纹，完成初始化和门户启用，等回执后再登记下一个。配置过期按[Web 接入](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/web.md)处理。Usage 可先空载。AI 在 /setup 建本地恢复管理员。**旧论文站专用目录先保持未启动。**
4. 按[设备接入](../superadmin-guide/bmc-integration.md)逐台登记真实 BMC，分别填写服务器、独立密钥、PAP 和角色映射。保存后回门户启用。新会话验证操作员、管理员、拒绝和本地应急。电源动作只能在允许中断的设备上验证。

## 三、进入维护窗口

关闭所有外部写入口和自动任务，保留管理通道。确认 SSH 作业、论文协作、Git 推送和编译已结束。核对备份和回退时间。先封存旧论文站，再接入节点，以免在原计算机上更改系统时仍有写入。

### 旧站停机与迁入

1. 记录旧站人数、管理员来源、工程总数、抽样工程 URL、所有者、协作成员、主文档摘要和 Git HEAD。记录实际数据挂载、附加配置及数据库镜像摘要。确认目标版本支持该站。RC16 支持范围见[独立站迁入](https://github.com/adm-cube-infra/Toolkit/blob/v0.1.0-rc.16/docs/overleaf.md)。
2. 在旧 Toolkit 执行 `bin/docker-compose stop sharelatex git-bridge`，再执行 `bin/stop`。核验全部已停、数据库正常关闭，防止旧站被拉起。完整归档旧目录并单独保护外置依赖，核验异机备份摘要。不要在原目录删改文件。
3. 从同一份冷备另建迁入目录，保留原数值属主、权限和完整 data。RC16 的 config 只接受 overleaf.rc、version、variables.env 和可选的 logo.png、.gitkeep。旧版工具可能留下 __old-version，完整备份保留，迁入副本排除。额外配置必须先确认用途。原站启用容器编译时配置顶层 `sandboxed_compiles: true`，另备编译镜像、桥接环境和 Docker Socket 权限。
4. 在门户登记 Overleaf，将签发配置放入 M 的专属目录。首次运行前禁止执行 bin/prepare、bin/up 或新站向导。先检查冷副本。看到意外配置、目录、版本或容量问题立即停止。

```bash
set -e
cd /root/cube-overleaf
chmod 600 config.yaml
bin/migrate --check /srv/old-overleaf-toolkit
bin/migrate /srv/old-overleaf-toolkit
bin/plan
bin/up
bin/status
```

5. 确认门户指纹并启用，限制访问。先通过原本地账号检查工程，再在 **授权管理 → 身份关联** 逐人预览，确认迁入管理员获得该实例管理权限。普通成员单独授予使用权。保留本地应急管理员。用新会话检查旧密码、旧令牌失效，生成新令牌验证 Git。两名普通成员互编、保存、重新打开并编译。

### 计算节点和台账

1. C1 完成后再做 C2。暂停旧采集服务并防止重启抢占，保留旧库。逐台在门户登记，核对原指纹及 IP。放置该节点配置并执行 `bin/up && bin/status`。对照 /etc/cube-node-uuid 后启用。保持原应急终端，另开连接验证。
2. 按节点授予 SSH，在身份关联预览确认登录名、UID、主组、原家目录及附加组。阻塞时先核对作业、挂载和本地特权，不能批量清组。按人提交，等待生效。新会话执行 `id`、`pwd`、`sudo -l`，核对原文件、旧密码拒绝和无权账号拒绝。发生串号立即停切。
3. 在 Usage 选择来源，M 的 Usage 目录重新执行 `bin/up`，两台 Compute 目录分别执行 `bin/collect`。核对新样本、队列、个人和管理员视图。按节点 UUID 和原 UID 另行关联历史。旧独立台账不自动合并。无采样显示未知。

## 四、统一开放

先验证内网，再切外网，入口切换时仍保持维护限制。RC16 的公网设置由 [Portal 部署手册](https://github.com/adm-cube-infra/Portal/blob/ce0a16c47da12d3378009caea70a7d268800ded9/Deploy.md)补齐。使用 Toolkit 的实际安装路径、同一份已锁定源码和现有 UUID。不要重复部署管理端。

- [ ] 核对内外网回调、登录退出、证书链、Nginx 及应用域名。切换旧站 A、AAAA、动态更新和 Tunnel 回源。缓存尚未过期时旧入口保持维护。检查公网客户端屏蔽内网解析后仍成功。
- [ ] 认证流程避免 Access 循环。门户、Usage、AI 控制台、SSH 和 BMC 分别验证允许及拒绝。AI 仅模型 API 路径免 Access，仍须 Key。论文站保留站内认证及 Git。公网不转发内部接入、身份绑定或策略接口。逐项检查替代域名与其他身份源。
- [ ] BMC 双连接器各自可达两台设备，轮流只留一侧，验证角色、拒绝和断开后重连。设备本地应急入口仍可用。
- [ ] 核对所有策略回执。若要留上线基线，在停写期间按[冷备流程](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/backup-restore.md)先停计算、再停业务、最后停管理，六个目录分别执行 bin/backup。加密异机保存整组和校验值。按管理、业务、计算顺序启动，重验主路径。
- [ ] 记录通过时间和执行人，明确批准后统一放开写入。立即复查新登录、保存、采集、邮件及告警。旧站、旧台账数据和恢复材料在复核完成前保持离线可用。

## 五、停止与回退

| 发现问题时 | 处理 |
|---|---|
| 尚未触碰旧系统 | 暂停接入，修复 M。旧生产继续提供服务 |
| 已停旧站，尚未开放写入 | 封住新站和 Git，停止新实例。确认无须保留的新数据后，恢复旧站原配置、依赖及入口，单独启动旧站并验证本地登录、读写、Git 和编译。对已完成的账号绑定另行登记处理 |
| 原机 SSH、身份或属主异常 | 停止下一节点操作，保留应急终端。先核对门户实际事务及本地映射。需要恢复独立登录时逐条预览、重设密码并复查原属主。系统级回退用接入前整机备份，隔离旧身份并核对管理端状态。不要仅覆盖 passwd 或单独回滚管理库 |
| 已经开放写入 | 先封入口并保存两边现状，核对新增工程、协作、Git、身份、用量和策略。优先原地修复。确需回退时由负责人批准增量保全和恢复点，再按同一批次恢复。禁止两边同时写入 |

解绑、镜像回退和更换 DNS 都无法恢复所有旧凭据。首次接入前的原机靠原机备份恢复。已有 Cube 实例才适用同版本的 bin/restore。涉及整机替换时先隔离旧机，按[恢复手册](../operations/reinstall.md)核对主机密钥、UUID 和回执。

### 在 Toolkit 管理机上补充 Access 配置

Portal 手动部署步骤中的 `src/Portal/config.yaml` 是站点配置副本。Toolkit 渲染时只临时创建它。如果目录中已有配置，先比对再合并。以下命令从现有实例生成一份受限副本，示例使用默认安装路径。仅在启用公网时执行。

```bash
cd /root/lab
umask 077
mkdir -p src/Portal
python3 - <<'PY'
import json, pathlib, yaml
root = pathlib.Path('/root/cube-management')
source = root / 'runtime/src/Portal'
cfg = yaml.safe_load((root/'config.yaml').read_text())
ids = json.loads((root/'runtime/state.json').read_text())['core_ids']
out = yaml.safe_load((source/'config.example.yaml').read_text())
out['site'] = {k: cfg['site'][k] for k in out['site']}
out['instances'].update(management=cfg['instance'], portal=ids['portal'])
out['portal'].update(cfg['portal'], dsn='dbname=cube_portal port=15432 host=/var/lib/cube-portal-socket')
out['smtp'] = cfg['smtp']
out['cloudflare'].update(cfg.get('cloudflare', {}))
with open('src/Portal/config.yaml','x') as f:
    yaml.safe_dump(out, f)
PY
```

接着按 Portal 部署手册填写团队名、OIDC 客户端和凭据路径。渲染公网配置时把手册的 `python3 src/Portal/configure.py` 换成 `python3 /root/cube-management/runtime/src/Portal/configure.py`，保留后续参数。不要复用其他站点的 UUID 或把这份副本提交到仓库。升级后复核公网反代、Access 凭据、SSH 入口及节点接入服务。
