# Overleaf 存量账号演练

仅供 Toolkit v0.1.0-rc.4 至 v0.1.0-rc.7 的全新一次性实验机。正式站点按 Ayakaleaf 部署指南接管原库并保留原密钥。不要在已有数据库、已发布公网或与其他用户共用的站点运行本脚本。

先用防火墙限制 Web 入口仅允许管理机和测试客户端。确保没有公网转发。准备好 Docker、TLS、DNS 与 Toolkit 的门户接入配置。执行 `bin/check`，在首次 `bin/up` 之前，改用以下命令启动一次演练。脚本仅在当前进程分阶段运行 Toolkit，源码不变。

```bash
# 在 Overleaf 的 Toolkit 目录运行，DOCS 指向已检出的 Docs
python3 -I "$DOCS/validation/overleaf-lab.py" --isolated-empty-lab
```

1. 等待终端输出独立站点已启动。此时仅在隔离网络临时开放自助注册，Cube 集成关闭。用浏览器访问 `/launchpad` 创建独立应急管理员。在独立浏览器上下文通过 `/register` 创建四个用户，用应急管理员在 `/admin/user` 将其中两个提升为管理员。
2. 每人各建两个工程，写入不同标记并重新打开。普通用户互相邀请为编辑者，从项目列表接受邀请，分别编辑并互相核对。
3. 一小时内在另一终端执行脚本提示的 `touch /run/cube-adopt-<实例 UUID>`。脚本停止独立站点，保留同一 MongoDB 和文件卷，恢复关闭注册的正式配置。首次集成启动使用一次性 `CUBE_ADOPT_INSTANCE_UUID`，随后移除并重新创建 Web 容器。遇到中断应保持网络隔离，停止测试站点并从空白环境重做。
4. 等待脚本成功退出，执行 `bin/status` 和 `bin/version`。在门户核实指纹并启用实例，确认自助注册关闭。按[身份关联](../superadmin-guide/identity-mapping.md)验证，不关联应急账号。完成内部验证后再接入公网。
