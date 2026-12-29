# GHCR 镜像发布与回滚

[部署导航](README.md) · [镜像锁](images.lock) · [切换工具](tools/ghcr.py)

## RC15 镜像对照

使用统一 Toolkit 时，按[版本选择](https://github.com/adm-cube-infra/Toolkit/blob/main/docs/upgrade.md)切换整个实例。下表对应 [RC15 镜像锁](https://github.com/adm-cube-infra/Toolkit/blob/v0.1.0-rc.15/images.lock)。各组件独立编号，切勿将镜像标签统一改成 Toolkit 版本。绑定服务由锁定的 Portal 源码构建。数据库镜像见[数据库锁](database.lock)。手动部署可自行选择数据库，镜像构建提交与仅补充文档的检出提交可能不同。

| 镜像 | 版本 | 构建提交 |
|---|---|---|
| cube-ai | `v0.1.0-rc.11` | [f6694d4c](https://github.com/adm-cube-infra/AI/commit/f6694d4c5e01a305ee30e8b579a30473793b4a5b) |
| cube-usage | `v0.1.0-rc.15` | [4285de27](https://github.com/adm-cube-infra/Usage/commit/4285de27aebc3edb06f7e6947f2475a93206ff74) |
| cube-ayakaleaf | `v0.1.0-rc.15` | [037ca0d2](https://github.com/adm-cube-infra/Ayakaleaf/commit/037ca0d28d0fe48062413d673f2fdb6cf5c89faa) |
| cube-git-bridge | `v0.1.0-rc.15` | [037ca0d2](https://github.com/adm-cube-infra/Ayakaleaf/commit/037ca0d28d0fe48062413d673f2fdb6cf5c89faa) |

以下切换工具仅用于手工维护的参考 Compose 项目。由 Toolkit 管理的实例请在外层目录操作，避免直接修改生成文件。

## 选择镜像

每个镜像使用一个多架构索引。镜像锁每行依次记录带版本的索引引用和源码提交。部署时按 SHA256 索引拉取，Docker 自动选择目标架构。不要把某一平台的子摘要当成索引。首次安装参阅各仓库 Deploy.md，保留原来的数据库、绑定服务、OIDC 和接收程序安装步骤。

| 仓库与默认分支 | GHCR 包 | 参考项目目录 | 切换的 Compose 服务 |
|---|---|---|---|
| [AI · main](https://github.com/adm-cube-infra/AI/blob/main/Deploy.md) | cube-ai | /root/lab/ai | ai |
| [Usage · cube-main](https://github.com/adm-cube-infra/Usage/blob/cube-main/Deploy.md) | cube-usage | /root/lab/cluster | web |
| [Ayakaleaf · cube-server-pro](https://github.com/adm-cube-infra/Ayakaleaf/blob/cube-server-pro/Deploy.md) | cube-ayakaleaf、cube-git-bridge | /root/lab/ov | sharelatex、git-bridge |

独立版 Usage 和 Ayakaleaf 继续分别使用 main、server-pro。本轮不构建 TeX Live。底层数据库镜像、绑定服务和采集器仍按组件手册安装。

## 切换已有站点

工具用于参考 Compose 布局。需 Python 3、Docker 和 Compose v2，使用默认回环端口，当前账号要有管理 Docker 和写入项目文件的权限。业务主机可与管理端分离。先保存服务配置、数据库备份和原镜像，确认升级与回滚都兼容数据库结构。安排维护窗口，每次只处理一项服务。不要同时轮换凭据、修改策略或运行其他部署任务。

在业务主机获取 Docs 仓库并保留 deployment 目录结构。在项目目录使用工具。以下以 Usage 为例，替换为表内的其他项目目录和仓库名即可。

```bash
cd /root/lab/cluster
tool=/root/Docs/deployment/tools/ghcr.py
python3 "$tool" pull Usage
python3 "$tool" apply Usage
docker compose ps
```

pull 仅下载并检查架构及源码标签。apply 也会执行拉取，核对现有服务引用并在当前目录写入 .cube-images.previous，保留上一个镜像引用及本地 ID。工具仅替换目标服务的 image 行，以 --no-build --no-deps --pull never 重建容器。Usage 使用 Compose 健康检查，AI 和 Ayakaleaf 还检查本地状态接口。出现错误会尝试还原 Compose 文件并重启原版本。主机断电或磁盘写满时需要人工检查现场。

确认门户登录、AI 鉴权、台账新快照和历史报表、Overleaf 编辑及 Git 克隆。应用层检查失败时，在原目录执行以下命令。

```bash
python3 /root/Docs/deployment/tools/ghcr.py rollback Usage
```

回滚前核对原镜像 ID 和当前项目引用，配置漂移或本地镜像丢失时停止。回滚仅切换镜像，不还原业务数据。若启动时进行了不可逆的结构迁移，先停写再按备份方案恢复。通过验收后保留上一版本镜像，下一次升级前把 .cube-images.previous 归档到受保护的备份目录。自定义项目布局可参照对应 Deploy.md 人工切换。

## 手动发布

1. 检查 GitHub Actions 列表，确认仅 Cube images 启用。同步上游时先检查 .github/workflows，移除或禁用新增的自动触发器。工作流只接收 workflow_dispatch，限制到组织仓库和指定分支。使用 GitHub 托管的标准 Linux 运行器，权限为 contents:read 与 packages:write。
2. 在 Actions → Cube images → Run workflow 中选择上表的默认分支，输入未使用的版本，例如 v1.2.0 或 v1.2.0-rc.1。查阅 [Actions 计费](https://docs.github.com/en/billing/concepts/product-billing/github-actions) 和 [Packages 计费](https://docs.github.com/en/billing/concepts/product-billing/github-packages)。当前公开仓库的标准运行器和公开包免费。避免启用付费大规格运行器。
3. 两个原生平台并行构建并测试。平台临时标签带运行编号、重试次数和架构。发布任务取两份子摘要，创建版本和 sha-完整提交号标签，验证索引只含 linux/amd64、linux/arm64。部分发布失败时不要改部署清单，先核对现有版本，再选用新版本重新发布。
4. 新包首次发布后，在组织 Packages 的每个包中进入 Package settings → Danger Zone → Change visibility，选择 Public。组织允许公开发布与现有包可见性需分别核对。公开前审阅镜像和许可证。详见 [GitHub 包权限](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility)。
5. 从 publish 摘要复制镜像和提交号，更新 images.lock 及组件手册。使用空 DOCKER_CONFIG 在两种架构上拉取、切换、回滚、再次部署，确认后再推广。Ayakaleaf 的两个镜像按同一次发布成组更新。避免使用 latest。

## 镜像保留

每次发布后及每月检查一次。汇总所有环境的当前索引、回滚索引、在途部署、归档清单和本地备份引用。用 docker buildx imagetools inspect 递归核对索引依赖的子摘要。即使是临时标签或无标签版本，也可能仍由有效索引引用。保留全部有效引用。若仓库只保留当前版本，须自行保存回滚所需的旧镜像和部署文件，并检查可以离线读取。仅对已确认不再引用的失败构建或过期版本，在包设置的版本列表中人工清理。删除后复查保留索引的匿名拉取。工作流无定时任务和自动删除权限。
