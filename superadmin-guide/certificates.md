# 内部证书与到期通知

从门户进入 **授权管理 → 证书管理**。仅启用的 IAM 超级管理员可以使用。查看和下载证书或私钥都写入操作记录，日志只保存操作者、证书标识、指纹、动作和结果状态。私钥经确认才发送，关闭预览即清空显示。下载副本由管理员保管。Web HTTPS 及其私钥由 Nginx 独立维护。

| 对象 | 首装期限 | 管理位置及影响 |
|---|---|---|
| 内部根 CA | 20 年 | M 的 /root/lab/ca.crt 与 ca.key。更换根时一并更换内部 TLS，并同步计算节点和接入包 |
| 内部 TLS | 10 年 | M 的 /root/lab/tls.crt 与 tls.key，authentik 的 Cube TLS 是同一份证书。轮换会重载 Nginx 和 LDAP |
| authentik 内部 JWT、默认签名 | 各 10 年 | authentik 数据库。首次部署沿用内置密钥重签，主动轮换会更换密钥，原令牌可能失效 |
| Usage MySQL CA、服务端、客户端 | 各约 10 年 | M 的 /var/lib/adm-accounting/mysql。沿用 MySQL 首装文件，轮换三张一组，重载 TLS，不替换账户认证用的 RSA 文件 |

## 操作与恢复

先在管理机单独加密备份证书、私钥和对应数据库，并保留应急登录。核对签发者和指纹，点击轮换，确认范围后等待操作记录显示已完成。策略变更与证书轮换分开记录。证书事务串行执行。切换中服务可能短暂中断。更换后复核全新浏览器登录、LDAPS、相关服务和所有计算节点，重新备份。

自动换根适用于 [SSO](https://github.com/adm-cube-infra/SSO/blob/main/Deploy.md)、[Portal](https://github.com/adm-cube-infra/Portal/blob/main/Deploy.md) 同机参考安装、Web 服务同机、已接入计算节点在线的环境。节点通过接入时固定的 SSH 主机密钥和受限命令分阶段安装新旧信任。切换后清除旧根并更新 /usr/local/share/cube-join/package.tgz。旧节点先随当前接入包升级绑定脚本。异机 Web、自定义卷、独立数据库、额外 TLS 客户端需另行协调信任，不要直接运行同机换根操作。

验证失败会尝试回滚。进程中断后，定时器再次运行时会根据 PostgreSQL 的 cert_events 和 M 的 /root/lab/cert-rollback.json 恢复。该临时文件含私钥，仅 root 可读。显示等待恢复时检查 journalctl -u cube-cert.service、节点连通性、服务状态和存储空间，修复后在管理机执行 systemctl start cube-cert.service。恢复完成前不要删除日志文件或人工覆盖证书。

## 固定邮件提醒

cube-cert.timer 每小时检查。到期前 180、90、30、7、1 天及已过期各提醒一次，目标为当前启用的 IAM 超级管理员。按剩余时间向上取整计算天数。错过完整提醒日不会补发旧通知。使用 Portal SMTP，测试收件箱仅记录接收事件。每张证书每位接收人的状态存于 cube_portal.cert_mail。更换指纹后重新计数。发送失败会重试，发送中发生进程崩溃时可能留下 sending 状态，先与 SMTP 日志核对再处理，避免重复投递。
