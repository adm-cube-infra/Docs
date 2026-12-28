"""Disposable, network-isolated RC4–RC7 test fixture. Run only in a new Overleaf Toolkit."""
import os
from pathlib import Path
import sys
import time
import yaml

root = Path.cwd()
os.umask(0o077)
if os.getuid() or sys.argv[1:] != ["--isolated-empty-lab"]:
    sys.exit("仅用于已隔离的全新验收环境")
if (root / "version").read_text().strip() not in {"v0.1.0-rc.4", "v0.1.0-rc.5", "v0.1.0-rc.6", "v0.1.0-rc.7"}:
    sys.exit("仅适配 Toolkit v0.1.0-rc.4 至 v0.1.0-rc.7")
sys.path.insert(0, str(root / "lib"))
import main
import web

cfg = yaml.safe_load((root / "config.yaml").read_text())
instance = main.canonical(cfg["instance"])
flag = Path("/run") / ("cube-adopt-" + instance)
if (main.ROOT != root or cfg["kind"] != "overleaf" or flag.exists()
        or (root / "data").exists() or (root / "runtime/state.json").exists()):
    sys.exit("需要未部署的独立验收实例")
original_proxy = web.proxy


def stage(ctx, info):
    original_proxy(ctx, info)
    path = web.project(ctx) / "variables.env"
    original = path.read_text()
    standalone = [line for line in original.splitlines() if not line.startswith(
        ("CUBE_", "EXTERNAL_AUTH=", "OVERLEAF_OIDC_", "OVERLEAF_ALLOW_PUBLIC_REGISTRATION="))]
    args = ("up", "-d", "--no-build", "--pull", "never", "sharelatex", "git-bridge")
    try:
        path.write_text("\n".join(standalone + [
            "OVERLEAF_ALLOW_PUBLIC_REGISTRATION=true", "CUBE_ENABLED=false", ""]))
        try:
            web.compose(ctx, *args)
            web.wait_for(lambda: web.app_ready(ctx), 240)
            print("独立站点已启动，浏览器完成操作后执行 touch", flag, flush=True)
            web.wait_for(flag.is_file, 3600)
            flag.unlink()
        finally:
            web.compose(ctx, "stop", "git-bridge", "sharelatex")
        path.write_text(original + "CUBE_ADOPT_INSTANCE_UUID=" + instance + "\n")
        web.compose(ctx, *args)
        web.wait_for(lambda: web.app_ready(ctx), 240)
    finally:
        path.write_text(original)
    # launch_leaf recreates the service without the one-time adoption setting.


web.proxy = stage
sys.argv = ["main.py", "up"]
main.main()
