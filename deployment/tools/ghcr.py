"""Pull pinned images and switch one existing reference Compose project."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import time
import urllib.request

SERVICES = {"AI": {"ai": "ai"}, "Usage": {"web": "usage"},
            "Ayakaleaf": {"sharelatex": "ayakaleaf", "git-bridge": "git-bridge"}}
URL = {"AI": "http://127.0.0.1:3000/api/status", "Ayakaleaf": "http://127.0.0.1:8081/status"}


def run(*args):
    return subprocess.check_output(["docker", *args], text=True).strip()


def images(repo):
    lines = Path(__file__).resolve().parents[1].joinpath("images.lock").read_text().splitlines()
    arch = run("version", "--format", "{{.Server.Os}}/{{.Server.Arch}}")
    if arch not in ("linux/amd64", "linux/arm64") or os.getenv("DOCKER_DEFAULT_PLATFORM", arch) != arch:
        raise SystemExit("Use the native Docker platform")
    result = {}
    for service, name in SERVICES[repo].items():
        image = "ghcr.io/adm-cube-infra/cube-" + name
        ref, revision = next(line.split() for line in lines if line.startswith(image + ":"))
        if not re.fullmatch(re.escape(image) + r":v[0-9.]+(-rc[.][0-9]+)?@sha256:[a-f0-9]{64}", ref):
            raise ValueError("Invalid image index")
        ref = image + "@" + ref.split("@")[1]
        print("Pull", ref, flush=True)
        subprocess.run(["docker", "pull", ref], check=True)
        info = json.loads(run("image", "inspect", ref))[0]
        labels = info["Config"]["Labels"]
        if info["Os"] + "/" + info["Architecture"] != arch or labels["org.opencontainers.image.revision"] != revision:
            raise ValueError(f"{service} platform or revision mismatch")
        print(service, arch, revision)
        result[service] = ref
    return result


def replace(text, service, image):
    pattern = rf"(^  {re.escape(service)}:\n(?:^    (?!image:).*\n|^\n)*?^    image: )[^\n]+"
    text, count = re.subn(pattern, lambda m: m[1]+image, text, flags=re.M)
    if count != 1:
        raise ValueError("Unexpected compose.yaml layout for " + service)
    return text


def write(path, data, mode):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        os.fchmod(f.fileno(), mode)
        f.write(data.encode())
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def switch(repo, action):
    path = Path("compose.yaml")
    if path.is_symlink() or not path.is_file() or os.getenv("COMPOSE_FILE"):
        raise SystemExit("Run in a reference project directory without COMPOSE_FILE overrides")
    backup = Path(".cube-images.previous")
    if backup.is_symlink():
        raise SystemExit("Invalid backup path")
    mode = stat.S_IMODE(path.stat().st_mode)
    before = path.read_text()
    services = SERVICES[repo]
    old = json.loads(run("compose", "config", "--format", "json"))["services"]
    if action == "apply":
        if backup.exists():
            raise SystemExit("Keep or archive .cube-images.previous before another upgrade")
        targets = images(repo)
        previous = {k: old[k]["image"] for k in services}
        ids = {k: run("image", "inspect", "--format", "{{.Id}}", v) for k,v in previous.items()}
        if targets == previous:
            return
    else:
        state = json.loads(backup.read_text())
        targets = state["previous"]
        if set(targets) != set(services):
            raise ValueError("Wrong rollback project")
        for k, v in targets.items():
            if old[k]["image"] != state["release"][k] or run("image", "inspect", "--format", "{{.Id}}", v) != state["ids"][k]:
                raise ValueError("Image changed since deployment")
    after = before
    for k,v in targets.items():
        after = replace(after, k, v)
    if path.read_text() != before:
        raise RuntimeError("Compose file changed during pull")
    if action == "apply":
        write(backup, json.dumps(dict(previous=previous, ids=ids, release=targets)), 0o600)
    up = ["compose", "up", "-d", "--no-deps", "--no-build", "--pull", "never",
          "--wait", "--wait-timeout", "180", *services]
    try:
        write(path, after, mode)
        config = json.loads(run("compose", "config", "--format", "json"))["services"]
        if any(config[k]["image"] != v for k,v in targets.items()):
            raise ValueError("Compose override changed the target image")
        run(*up)
        if repo in URL:
            client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            for _ in range(60):
                try:
                    with client.open(URL[repo], timeout=3) as response:
                        if response.status == 200:
                            break
                except OSError:
                    pass
                time.sleep(2)
            else:
                raise RuntimeError("Application readiness check failed")
    except BaseException:
        write(path, before, mode)
        run(*up)
        if action == "apply":
            backup.unlink()
        raise
    if action == "rollback":
        backup.unlink()
    print(repo, action, "OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["pull", "apply", "rollback"])
    parser.add_argument("repo", choices=SERVICES)
    args = parser.parse_args()
    if args.action == "pull":
        images(args.repo)
    else:
        fd = os.open(".", os.O_DIRECTORY)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        switch(args.repo, args.action)
