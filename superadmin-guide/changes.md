# 账号、凭据和网络变更

[换 IP 操作手册](../operations/change-ip.md) · [平台文档](../README.md) · [账号权限](../admin-guide/roles.md) · [证书轮换](certificates.md) · [完整命令](https://github.com/adm-cube-infra/Portal/blob/main/Deploy.md)

## 管理入口

初装后使用 akadmin 创建自己的人员账号，授予 IAM 超级管理员，另开浏览器确认能进入门户和原生管理后台。为初始账号保留强密码并安全保管。若决定停用，由另一名已验证的超级管理员执行。不要通过原生后台移除最后一个可登录的管理员。

## 凭据由谁维护

| 对象 | 操作入口 | 需确认的结果 |
|---|---|---|
| 目录读取、权限同步、统一退出、门户 OIDC | 证书管理 | 记录与指纹变化，重新登录、权限投影和退出均成功 |
| LDAP 和受限 SSH 通道 | 证书管理 | 所有计算节点在线，逐台核对分发回执及 SSH 登录 |
| AI、Usage、Overleaf | 应用管理，先维护再轮换 | 站点接收程序与绑定端通过预检，启用后新会话进入原账号 |
| 通用 OIDC 或新登记实例 | 应用管理，接入配置 | 将新密钥配置在对应客户端 |
| BMC | 应用管理，接入配置 | 手动将新密钥填到设备，启用后只允许已授权账号 |
| 节点推送、令牌、托管的采集连接和采集口令 | 计算节点接入，先维护再轮换 | 节点事件、策略回执、台账快照和采样时间均更新 |

仅完成页面提交无法确认分发成功。轮换期间请勿并行维护同一实例。保留应急管理通道和独立备份，出现异常时记录版本、实例 ID 和回执，不将密钥放进截图、聊天或工单。门户允许超级管理员显式查看或下载管理端保管的凭据，节点本地生成的私钥保留在该节点。

## 跨机连接与地址更新

| 需要调整的连接 | 设置位置 | 变更后 |
|---|---|---|
| M 与计算节点间的 SSH、上报及转发 | Portal 和 Compute 的 config.yaml，site.transport 选 dns 或 ip | 切换模式时重新渲染并刷新固定公钥。DNS 模式下更换 IP 无需重新渲染 |
| 管理节点 IP 和域名 | 各仓库的 site.management_ip、internal_domain、host_suffix，部署目录 site 和 Nginx | 核对监听、来源限制、容器解析和证书 |
| 独立 Web 主机的 SSH | Portal 的 web_trust.host 和 port | 同步更新 web-hosts，复核登记公钥 |
| Web 业务入口、认证回调 | 接入时填写的业务地址及站点自身配置 | 保持原 URL 可减少 OIDC 变更，单独核对反代 |
| BMC | 设备端 RADIUS 设置及门户登记的实际来源 IPv4 | 在维护窗口核对本地登录和认证结果 |

新装采用 DNS 模式。固定各机器的完整域名，每个名称对应一个 IPv4。管理机与各计算节点上的 /etc/cube-addresses.yaml 保存 management 域名。业务机可附加 web 域名。更换同一机器的 IP 时，更新网卡和指向该机的 A 记录。开发环境才手动维护 hosts。保留原登录域名、SSH 主机密钥及账号关联。

各端 cube-addresses.timer 每轮检查结束约一分钟后重试。解析延迟期间可能出现短暂中断。管理机核对本机地址，计算节点地址变化须通过已登记公钥核验。需要立即刷新时执行 `systemctl start cube-addresses.service`，再检查 `journalctl -u cube-addresses -n 40`。核对 SSH、策略回执、各站登录退出和采集。涉及设备固件、外部网络、独立代理或新网段时，另行核对配置。详见 [Portal 网络维护](https://github.com/adm-cube-infra/Portal/blob/main/Deploy.md)。
