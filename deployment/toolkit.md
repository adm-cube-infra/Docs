# Toolkit 部署与卸载

[部署导航](README.md) · [ARM64 内网验收](../validation/rc8.md) · [开发待办](../TODO.md)

[Toolkit 仓库](https://github.com/adm-cube-infra/Toolkit) · [管理端](https://github.com/adm-cube-infra/Toolkit/blob/main/Management.md) · [计算节点](https://github.com/adm-cube-infra/Toolkit/blob/main/Compute.md) · [业务机](https://github.com/adm-cube-infra/Toolkit/blob/main/Web.md)

## 选择部署入口

一份门户配置对应目标机上的一份 Toolkit。使用同一发行版本部署管理端和各实例，先执行 `bin/select-version v0.1.0-rc.8` 再初始化或放入配置。版本号与 YAML 的配置格式、GHCR 镜像标签分别管理。已部署的实例先阅读[升级准备](#overleaf-的内层工具与升级准备)。

若访问 GitHub 需要代理，首次安装和后续更新时都要为运行命令的账号配置代理，包括在计算节点执行 `bin/collect` 时。管理端与站点内网地址应走直连。

## 实施与验收顺序

1. 管理员先在目标机配好网络、软件源、时间、解析和应急账号。管理端与 Web 机预置 HTTPS 证书和私钥。默认路径是 `/etc/cube/tls/fullchain.pem` 和 `/etc/cube/tls/privkey.pem`。门户下载的配置只包含路径，不传输站点私钥。
2. 在管理机克隆 Toolkit，执行 `bin/init`，编辑 config.yaml 后执行 `bin/up`。管理机同时提供 SSO、门户和管理 SSH。BMC RADIUS 可选，固件设置和通用 OIDC 继续按各自的手册操作。
3. 超级管理员在门户逐个登记实例。接入前先准备所需 DNS，每次只处理一个。下载的 config.yaml 含一次性令牌，按凭据保管。在目标机独立克隆一份 Toolkit，将该配置放入仓库根目录并执行 `bin/up`。等待健康回执，核对 UUID、地址和主机公钥指纹，再确认启用。若采用手动 JSON 或原计算节点安装器，勿与 Toolkit 交叉接管同一实例。
4. 采集范围变化后，在 Usage 机对应实例执行 `bin/up` 更新采集账号，再到相关计算节点执行 `bin/collect` 同步转发和采集任务。登录台账核对实时快照与报表。没有安装 Usage 的计算节点仍然可以独立使用。
5. 需要移除时先备份和停用，在目标机执行 `bin/remove`，确认门户已解除关联。恢复原实例时在原目录保留凭据和数据，下载同一 UUID 的新配置，执行 `bin/up` 后重新确认启用。永久注销会封存标识。强制解除不能证明机器已清理。

## 一个应用实例一份 Toolkit

使用同一个 Toolkit 仓库。同机部署多个应用或多个同类实例时，每个实例独立克隆一份，分别保管 config.yaml、运行状态和密钥。目录名便于识别，资源归属以实例 UUID 为准。门户不增加主机注册流程，不下发远程安装或卸载命令。

- 管理机首次部署由本地管理员运行 `bin/init`，填写配置后运行 `bin/up`。一份管理端 Toolkit 协调 SSO、Portal 和管理节点 SSH，保留各自的实例 UUID。RADIUS 按需安装，移除单台 BMC 不得影响其他设备。
- Compute、AI、Usage、Ayakaleaf 由超级管理员在门户登记实例，下载一份 config.yaml，复制到目标机对应目录，运行 `bin/up`。配置文件按凭据保管。一次性令牌只用于接入，成功后清除。门户收到健康检查回执后由超级管理员确认启用。重复执行不得重置已有凭据、UUID 或数据。
- 正常移除时先在门户停用，再由超级管理员到目标机执行 `bin/remove`，门户收到回执后解除关联。机器已损坏时可从门户强制解除管理关系。取消接入和强制解除仅改变 IAM 侧状态，不能据此认定目标机已清理。

## 在 Docker 中查找实例

Web 容器名由应用类型、完整 UUID 和组件组成。例如，Usage 同一实例的两个容器为 `cube-usage-<UUID>-web` 和 `cube-usage-<UUID>-mysql`。AI 使用 `cube-ai` 前缀，Ayakaleaf 使用 `cube-ayakaleaf` 前缀。组件名和旧部署升级步骤见 [Toolkit Web 指南](https://github.com/adm-cube-infra/Toolkit/blob/main/Web.md)。认证、目录与 RADIUS 的命名见[管理节点容器命名](#管理节点容器命名)。

从门户复制实例 UUID 后，可用下面的命令查找对应容器。管理脚本使用实例标签或 Compose 服务名，避免依赖容器名的具体格式。

```bash
read -r -p '实例 UUID ' uuid
docker ps -a --filter "label=org.cube.instance=$uuid" --format '{{.Names}} {{.Status}}'
```

## 资源归属

| 资源 | 管理规则 |
|---|---|
| 应用容器、Compose 网络、端口、systemd 单元、Nginx 站点文件 | 按实例登记归属，部署前检查冲突。只清理本实例创建且仍归本实例所有的资源 |
| MySQL、PostgreSQL、MongoDB、Redis | 需要容器时各实例独立运行。即使使用同一引擎和版本，也只共享镜像层。数据库使用独立凭据、卷、备份与恢复流程 |
| 实例数据 | 放在对应 Toolkit 的 `data/`，按引擎分子目录。安装前核对实际挂载，不自动接管旧目录或已有数据库 |
| Docker Engine、Nginx 本体、共享 HTTPS 证书、系统软件包、镜像缓存 | 属于宿主机，移除最后一个实例也不得删除 |
| 外部数据库 | 后续可选支持。生命周期由管理员维护，Toolkit 不删除数据库、表、账号或外部数据卷 |

例如同机的两个 Usage 实例各有一套 MySQL 容器和数据目录。移除其中一个时，另一个的数据库、采集连接和报表必须保持可用。

## 本地命令边界

| 命令 | 行为 |
|---|---|
| `bin/stop` | 只停止本实例服务，保留容器、配置、数据及凭据 |
| `bin/backup`、`bin/restore`、`bin/rekey-hosts` | [系统重装恢复](https://github.com/adm-cube-infra/Toolkit/blob/main/Recovery.md)。同批停机后分别备份，管理端先恢复，必要时更新 SSH 主机信任，随后恢复业务和计算节点 |
| `bin/remove` | 清理本实例容器、专属网络和系统集成配置。保留业务数据、恢复所需密钥、配置和资源归属记录 |
| `bin/purge` | 仅限已卸载的 Web 服务。展示待删除资源及实际数据路径，二次确认并输入完整实例 UUID 后，才可删除本实例专属数据和凭据。不得删除共享资源或外部数据库 |

移除前核对本地登记的 UUID、容器与卷归属、实际挂载及路径。若归属不明、目录被替换、挂载指向其他实例或 UUID 不符，停止操作并说明原因。禁止通过宿主机全局清理命令实现实例卸载。保留数据不自动恢复已撤销的 IAM 身份，重新接入仍需核对实例与数据的绑定关系。

## 节点重新接入后

1. 在原机用原部署目录、主机密钥和新签发的同一 UUID 配置执行 `bin/up`。核对主机指纹后确认启用，验证 SSH。
2. 逐个核对关联的 Usage。在业务机相应目录执行 `bin/up`，在计算节点运行 `bin/collect`。查看各实例最新快照。
3. 节点离开授权范围会停止原记录共享。若成员报告中缺少已恢复节点，超级管理员应打开**身份关联**，选择对应台账和节点记录。核对原 UID、时间段及归属，确认是否重新共享。按[多台账说明](../operations/usage-cluster.md)检查节点管理权和报表。

## 只部署 Ayakaleaf

已有单站点的管理员可以继续使用 [Ayakaleaf-toolkit](https://github.com/adm-cube-infra/Ayakaleaf-toolkit/blob/master/Deploy.md)。组织的应用镜像和 Git Bridge 由该工具的镜像清单配套指定。项目名决定容器前缀。使用门户配置的新部署直接选本文的统一 Toolkit。

## 管理节点容器命名

SSO 使用 `cube-sso-<SSO UUID>-<组件>`，组件为 `postgresql`、`server`、`worker` 和 `ldap`。管理节点与 SSO 各有自己的 UUID。

多台 BMC 共用 `cube-bmc-<Outpost UUID>-radius`。UUID 来自 authentik 的 Cube BMC Outpost，与单台设备的 UUID 分开保存。增删设备时容器名保持不变。Compose 项目仍为 `cube-bmc-radius`。

用项目和服务名定位容器，包含停止的实例。

```bash
docker compose -p auth ps -a
docker compose -p ldap ps -a
# 已安装 BMC 时执行
docker compose -p cube-bmc-radius ps -a
```

早于 UUID 容器命名的管理机须先迁移容器名及归属记录。

## 选择发行版本

### Overleaf 的内层工具与升级准备

RC8 由 Cube Toolkit 按 `versions.lock` 安装 [Ayakaleaf-toolkit](https://github.com/adm-cube-infra/Ayakaleaf-toolkit)。从旧的平铺布局切换时，**先在原版外层执行 `bin/backup`、`bin/stop`，再切换版本**。冷备要和原版工具一起保留。首次安装请让工具创建内层目录，不要预先克隆进去。

- 从外层执行 `bin/up`、`bin/start`、`bin/stop`、`bin/backup` 和 `bin/restore`，使接入服务与站点保持一致。
- 内层目录是 `data/ayakaleaf-toolkit/`。可进入该目录运行 `bin/doctor` 和 `bin/docker-compose ps`。站点自定义项写入内层 `config/variables.env`，回到外层用 `bin/plan`、`bin/up` 生效。请勿覆盖外层托管的注册和 OIDC 设置。
- 默认从本站 `/logo` 加载标识。可替换内层 `config/logo.png`。HTTP/2 默认开启，HTTP/3 由外层 `http3: true` 启用。详见 [Web 维护手册](https://github.com/adm-cube-infra/Toolkit/blob/main/Web.md#overleaf-的-nginx-与-logo)。
- [独立站点配置样本](https://github.com/adm-cube-infra/Ayakaleaf-toolkit/tree/master/examples/adm-cube) 用于对照。迁移前请保管好原有凭据，样本中的秘密字段为空。

### 候选版选择

当前候选版为 `v0.1.0-rc.8`。升级前安排维护窗口，按恢复指南手动冷备。建议顺序如下。

1. 在每份 Toolkit 目录中选择同一候选版。管理端先执行 `bin/plan`、`bin/up`，检查认证和门户。
2. 在 Usage 所在主机运行 `bin/plan` 和 `bin/up` 完成数据库迁移，检查历史报表和节点来源。旧采集器可以继续写入旧格式。请勿先启用新版采集器。
3. 各计算节点依次运行 `bin/plan`、`bin/up`，有台账的节点另执行 `bin/collect`。等满一个统计周期后检查报表、采集健康和队列。新版把有效全零的用户观测合并记录，保留质量和覆盖时长。回退到不支持覆盖表的旧 Web 会漏读这部分数据，跨版本恢复应使用配套冷备。
4. AI、Overleaf 在各自目录执行 `bin/plan`、`bin/up`。核对各容器的日志轮转。AI 运行日志默认按 14 天、512 MiB 清理，历史用量和账单保留。

从 RC4 开始，每份 Toolkit 的持久业务数据位于本目录的 `data/`。早于 RC4 的目录布局请重新部署。RC4 至 RC7 的 Overleaf 平铺目录按上方升级准备处理。正式发布待实际部署后确认。当前 `stable` 没有可选版本。已记录旧 `v0.1.0` 的实验机不能原地降级到候选版，请使用全新实验机。

公网反代模板已修复原生管理后台跳转携带回源端口的问题。已有站点需按 [Portal 公网反代说明](https://github.com/adm-cube-infra/Portal/blob/main/Deploy.md#公网反代与发布)更新 Nginx 公网站点并重载。每个发行标签固定一套脚本、源码提交和镜像锁。根目录的 `version` 随 Git 标签切换，`config.yaml` 的 `version: 1` 仅描述配置格式。请勿手动改动版本文件来升级。

在可信的独立 Toolkit Git 目录中，以 root 运行以下命令。目标机需要 Git、Python 3 和 `gpgv`。新管理机可先选择版本，再执行 `bin/init` 和编辑配置。已有实例保留原配置和运行目录。

```bash
bin/version
bin/select-version v0.1.0-rc.8
```

也可把参数换成 `latest` 选择最新版本（含候选版），或用 `stable` 仅选择正式版。没有匹配标签就停止。版本按主、次、补丁和候选序号的数值排序，同号正式版优先。建议先在管理机确定完整标签，再在其他实例选择相同标签。

工具从 origin 拉取对应标签，使用切换前目录中的 `release-key.asc` 和 `gpgv` 核对签名，检查版本文件和两份锁文件，再切换到该提交。首次获取 Toolkit 必须使用可信渠道。发布公钥指纹为 `706041A2F77B0B27F556BD18E36F9B26ADE267B7`。本地已跟踪的文件有改动时先处理差异。切换后处于分离 HEAD，后续仍用 `bin/select-version` 选版。要重新跟随开发分支时显式执行 `git switch main` 和 `git pull --ff-only`。

选择版本不会操作服务。已有实例还需执行以下命令。

```bash
bin/plan
bin/up
bin/version
bin/status
```

`bin/version` 分列目标版本和上次成功应用的版本，附两份锁文件的联合摘要前 12 位。摘要便于对照本地修改，签名核验发生在选版时。旧实例首次运行会显示未记录，成功执行 `bin/up` 后补记。只有发行元数据变化时，核验服务并更新记录即可。在役实例拒绝切换到更低版本，选择旧版测试请使用干净目录和隔离数据。

## 在原目录升级

以下示例适用于仍跟随 main 的目录。已切换到发行标签时省略 Git 拉取步骤。在各实例自己的 Toolkit 目录操作，保留 `config.yaml`、`runtime/` 和数据目录。首次从旧版切换时，先完成一次原配置下的更新，建立版本记录。管理机须已使用 UUID 容器命名。日常启停仍用 `bin/start`、`bin/stop` 和 `bin/restart`。

```bash
git pull --ff-only
bin/plan
bin/up
bin/status
```

- `config.yaml` 的 `version: 1` 表示配置格式。部署版本随 Toolkit 中的 `versions.lock`、`images.lock` 和部署脚本更新。普通升级无需改配置格式版本，也不要重新执行 `bin/init`。若自行选版，源码填完整提交，镜像同时锁定标签、摘要和构建提交。自行修改锁文件后须先处理与上游更新的差异。
- `bin/plan` 显示本实例相关的提交、镜像和配置变化。它可能读取门户状态或填充源码缓存，不停止服务。预览与执行之间如有变化，以执行时检查为准。避免多人同时修改部署目录。
- 先升级管理机，待健康检查通过后逐个升级业务实例和计算节点。计算节点软件更新需先在门户点 **进入维护** 和 **更新组件**，升级后确认启用。初次接入仍按原流程下载配置。
- 有版本变化时安排维护窗口。请先手动冷备份并核验归档，更新通过后记录新版本。相同版本重复运行只启动和检查，Usage 还会同步采集来源。升级与来源同时变化时，请在升级成功后再运行一次 `bin/up`。
- 自动恢复仅覆盖组件能够验证的范围。需要数据库降级、主机恢复或跨版本身份迁移时，按组件指南处理。冷备份包含敏感信息，原部署目录以外的 HTTPS 私钥、外部数据库和用户文件须单独备份。

详细操作见 [管理机升级](https://github.com/adm-cube-infra/Toolkit/blob/main/Management.md#在役管理机升级)、[计算节点更新](https://github.com/adm-cube-infra/Toolkit/blob/main/Compute.md#在役更新) 和 [Web 更新](https://github.com/adm-cube-infra/Toolkit/blob/main/Web.md#在原目录更新版本)。
