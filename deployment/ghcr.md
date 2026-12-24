# GHCR 镜像发布与回滚

[部署导航](README.md) · [镜像锁](images.lock) · [切换工具](tools/ghcr.py)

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

每次发布后及每月检查一次。汇总所有环境的当前索引、回滚索引、在途部署、归档清单和本地备份引用。用 docker buildx imagetools inspect 递归核对索引依赖的子摘要。即使是临时标签或无标签版本，也可能仍由有效索引引用。保留全部引用和至少一套实测可回滚版本。仅对已确认不再引用的失败构建或过期版本，在包设置的版本列表中人工清理。删除后复查保留索引的匿名拉取。工作流无定时任务和自动删除权限。

## v0.1.0-rc.1 发布记录

| 组件 | 手动任务 | 构建提交 |
|---|---|---|
| AI | [运行记录](https://github.com/adm-cube-infra/AI/actions/runs/51608749566) | [3fa4f55](https://github.com/adm-cube-infra/AI/commit/3fa4f55f43afb23ede12b0b3e5a1ab4feb539074) |
| Usage | [运行记录](https://github.com/adm-cube-infra/Usage/actions/runs/51608750016) | [dd3a391](https://github.com/adm-cube-infra/Usage/commit/dd3a391f408a689c7ed5e52b6a061ca79a7b7ddd) |
| Ayakaleaf 与 Git Bridge | [运行记录](https://github.com/adm-cube-infra/Ayakaleaf/actions/runs/51608907826) | [b070814](https://github.com/adm-cube-infra/Ayakaleaf/commit/b0708148d63954e6e8154717479521862a03fe09) |

首次 Ayakaleaf 构建遇到 ARM64 运行器未预设 Java 路径，改成显式安装 JDK 21 后重新构建。四个包均验证版本标签和完整提交号标签指向同一索引，使用未登录客户端读取两个平台的清单。每种架构的参考业务主机各使用空 Docker 凭据目录，按索引拉取，核对原生平台和源码标签。验证基于已有的两套异机测试环境，保留业务数据。独立版、真实外网、实体 GPU 和容器化 TeX 编译不在此次镜像验收范围内。

两套环境对 AI、Usage 和 Ayakaleaf 分别执行 apply、rollback、apply。Ayakaleaf 与 Git Bridge 始终成组切换，应用启动期间状态接口可能暂时返回 502，等待就绪后再测试。检查台账历史汇总和新采集写入、有效 API Key 和匿名调用、原有 Overleaf 项目及 Git 令牌、跨站会话退出。回滚目标是业务主机保留的上一个本地构建版本。本次未执行数据库回退。
