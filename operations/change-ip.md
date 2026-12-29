# 换 IP 操作手册

[文档首页](../README.md) · [固定版本部署](../deployment/four-nodes.md) · [计算节点接入](../superadmin-guide/node-enrollment.md) · [BMC](../superadmin-guide/bmc-integration.md)

双栈站点的用户入口可同时发布 A 和 AAAA 记录。仅公网或内网 IPv6 地址变化时，更新对应 AAAA，等解析生效后以 `curl -6` 验证 HTTPS，并检查 SSH。内部回调、策略下发、主机信任与来源限制继续依赖固定 IPv4。不要将管理机内部地址改为只有 AAAA 的名称。

适用于已安装地址检查服务、使用 DNS 模式的同一台机器。保持主机密钥、域名、业务实例和账号不变。以下示例地址均需替换。命令以 root 执行。

已部署实例 UUID 与多网卡访问的环境，操作前后在门户核对原 UUID。仅为终端增加虚拟网络访问时，只改终端解析，保持管理网络的解析不变。管理机实际换 IP 时检查五类站点的内网监听地址与 `$cube_lan_address` 同时更新，并复核防火墙。

**常规步骤**：保留控制台或应急登录，修改网卡地址，更新指向这台机器的 A 记录。等各端解析正确后，等待自动检查，或在对应机器执行 `systemctl restart cube-addresses.service`。不会修改外部 DNS、网卡或防火墙。

| 换地址的机器 | 更新哪些记录 | 可以主动刷新哪些机器 |
|---|---|---|
| 计算节点 C1 | 该节点登记页显示的完整名称，例如 server1-demo.internal.example.org | 管理机 M |
| 管理机 M | management、id、portal 以及同机业务的内网名称 | 先 M，再各计算节点与独立 Web 主机 |
| 独立业务机 | 业务域名和受限 SSH 通道的主机名 | 对应业务机 |
| 独立 BMC 网口 | 按 RADIUS 实际来源核对，见下文 | 设备及其接入配置需单独处理 |

## 1. 换址前

1. 安排短暂停机窗口，等待节点接入、策略下发、密钥和证书轮换结束。准备配置及数据库备份。确认可以通过本地控制台进入，不要只依靠即将断开的 SSH 连接。
2. 记录原 IP、掩码、网关、DNS 记录及 TTL、节点标识和主机公钥。若能调整 TTL，提前至少一个原 TTL 降低它。每个内网名称应只返回一个 IPv4。开发环境可用 hosts 模拟，生产环境核对旧 hosts 没有盖住 DNS。
3. 检查目标地址没有被其他节点占用。计算节点地址必须在管理端配置的允许网段内。跨网段、重装、替换服务器、修改认证域名或业务 URL 需单独规划。

```bash
ip -4 -br address
ip route
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
cat /etc/cube-addresses.yaml
systemctl is-enabled cube-addresses.timer
systemctl list-timers --all cube-addresses.timer
```

DNS 模式的运行配置举例：

```yaml
management: management-demo.internal.example.org
```

如果没有该文件或单元，先按 [Portal 升级说明](https://github.com/adm-cube-infra/Portal/blob/main/Deploy.md)及 [Compute 升级说明](https://github.com/adm-cube-infra/Compute/blob/main/Deploy.md)安装。若配置值为数字 IP，先完成 DNS 模式升级。独立 Web 主机另有 web 字段。

## 2. 计算节点换 IP

以 C1 从 192.0.2.11 改到 192.0.2.21 为例。网卡配置由本站网络工具管理。更新 server1-demo.internal.example.org 的 A 记录，保留原登记。无需移除节点、重新签发接入令牌或重新授权。

在 M 上确认下列命令只输出新 IP，再立即刷新。若仍是旧值，检查 TTL、递归解析器及本机 hosts。DNS 更新期间登录和采集可能暂时中断。

```bash
getent ahostsv4 server1-demo.internal.example.org | awk '{print $1}' | sort -u
systemctl restart cube-addresses.service
systemctl show cube-addresses.service -p Result
journalctl -u cube-addresses.service -n 40 --no-pager
```

管理端用已登记的 SSH 主机公钥核对新地址，通过后更新登记、转发来源限制和已安装的台账清单。若主机密钥不符，停止并在机器控制台核实，不要删除已登记公钥绕过检查。

打开门户的计算节点接入页，复核地址和原指纹。使用获授权成员新开 SSH，会话列表应出现该连接。检查 Usage 最新快照和采样时间均在变化。若保留旧 IP 作为过渡地址，确认出站连接实际使用新 IP。在 C1 上按需重连：

```bash
ip route get "$(getent ahostsv4 management-demo.internal.example.org | awk 'NR==1{print $1}')"
systemctl restart cube-agent
# 以下两项仅适用于安装 Usage 采集的节点
systemctl restart cube-forward
systemctl is-active cube-forward accounting-collector
```

## 3. 管理节点换 IP

在 M 的网卡上配置新 IP，条件允许时先保留旧 IP。同步更新管理名、ID、门户和位于 M 的业务站点。异机业务站点保留原地址。分别在 M、计算节点、业务主机和终端检查解析。

```bash
for host in management id portal; do
  getent ahostsv4 "$host-demo.internal.example.org" | awk '{print $1}' | sort -u
done
```

在 M 上执行下列命令。地址服务会检查新 IP 是否属于本机，使用现有内部根重新签发内部 TLS，并更新参考部署中的反代、LDAP、受管服务和接入包。期间可能重建 Web 容器。保留原域名时无需改公网 HTTPS 证书。

```bash
systemctl restart cube-addresses.service
journalctl -u cube-addresses.service -n 40 --no-pager
nginx -t
systemctl is-active nginx cube-policy cube-check cube-push cube-slo cube-delivery
cd /root/lab
source ./site
openssl verify -CAfile ca.crt -verify_ip "$M" tls.crt
openssl verify -CAfile ca.crt -verify_hostname "management${SUFFIX}.${IN}" tls.crt
curl -fsS "https://$M/-/health/ready/" -o /dev/null
```

再在每台计算节点及独立业务主机执行 `systemctl restart cube-addresses.service`，或等待自动检查。计算节点复核 `systemctl is-active sssd cube-agent` 和 `getent passwd 已授权用户名`。新开浏览器验证门户与各业务站点的登录和统一退出，再检查 SSH、新策略回执、Usage 采集和 BMC。确认稳定后移除旧地址并恢复 TTL。

## 4. BMC、外部网络与允许网段

- 系统网口和 BMC 网口独立。只改计算节点系统 IP，BMC 的 RADIUS 来源通常不变。
- M 换 IP 时，设备若直接填写服务器 IP，手动修改该项。设备通过固定的路由器地址访问时，更新 UDP 1812 或实际端口的转发目标。核对防火墙和安全组。
- RADIUS 按服务端收到的设备源地址做 /32 匹配。BMC 或 NAT 后的来源变化时，保留本地应急登录，按[设备接入指南](../superadmin-guide/bmc-integration.md)重新登记并配置共享密钥、权限。单改 DNS 不会更新该规则。
- 允许接入网段来自 M 的 /root/lab/site 中的 LAN，对应 Portal config.yaml 的 portal.enrollment_network。当前仅支持一个 IPv4 CIDR。示例 192.0.2.0/24 允许 192.0.2.21，不含 192.0.3.21。变更网段须重新渲染和部署 Portal 的登记与校验程序，并同步更新 Nginx 上报来源规则。先核对全部存量节点，不要直接放开所有来源。
- 外部防火墙、Cloudflare 源站、自定义代理、非参考目录和容器中的静态映射需要独立核对。本轮没有演练公网与独立业务机换址。

## 5. 失败时怎么退回

保留控制台。先恢复原网卡、路由和 DNS 记录，确认每个相关主机已解析到旧 IP，再按上面的顺序刷新。查看 `journalctl -u cube-addresses.service -n 80`，区分解析错误、地址未配置、SSH 主机密钥不符与服务启动失败。默认每轮结束约一分钟后再次检查，DNS 缓存时间另计。

管理机和独立 Web 主机的本机配置备份在 /var/lib/cube-addresses/backup-*，计算节点在 /var/backups/cube-addresses/。备份含敏感材料，禁止公开。手动还原前核对最近成功的状态和轮换记录，避免将旧密钥覆盖到运行环境。多机变更没有统一回滚保证。检查[验收清单](../validation/checklist.md)后再结束维护。
