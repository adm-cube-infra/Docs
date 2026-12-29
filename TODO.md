# ADM Cube 待办

[文档导航](README.md) · [当前验收](validation/rc14-three-hosts.md) · [正式切换](deployment/three-hosts.md) · [平台设计](architecture/platform-design.md)

这里记录下一轮开发、专项测试和现场验收事项。已通过的测试见当前验收文档。

## 现场验收

- [ ] 到货时重新核对发行版、三个锁文件、数据库及旧站版本，按[变更范围](deployment/three-hosts.md)复测。核实正式 SMTP、生产沙箱编译及实际模型渠道。

- [ ] RC14 已演练三机内外网和 BMC 双连接器。上线时在实际拓扑逐个确认内外网域名、证书、反代、来源限制和 Cloudflare Access 登录与撤权。公网入口不得转发内部策略接口。
- [ ] 在实际 NVIDIA 和沐曦设备上对照进程、显存和报表，检查零值、未知值及用户退出后计量。按实际并发验证长区间查询和导出。
- [ ] 实体 BMC 复核操作员 H=3 的电源控制、管理员 H=4 的配置权限、共享 KVM 和虚拟介质开关及降级、撤销后重新登录。

## 暂缓

- [ ] [BMC 管理节点故障时的外网应急访问](superadmin-guide/bmc-integration.md#外网访问方案)。待有独立入口后评估。
- [ ] 双管理节点高可用。具备备用设备后评估内网入口切换、数据库复制和切换演练。
