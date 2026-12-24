#!/usr/bin/env bash
# Local read-only checks for the reference Debian deployment. Run as root.
set -euo pipefail
check_units() {
  for unit in "$@"; do
    if ! systemctl is-active --quiet "$unit"; then
      echo "inactive: $unit" >&2
      exit 1
    fi
    echo "active: $unit"
  done
}
case "${1:-}" in
  before)
    hostname
    nproc
    df -h /
    timedatectl show -p NTPSynchronized
    sshd -t
    ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
    sha256sum /etc/machine-id
    ;;
  portal)
    check_units cube-policy cube-check cube-push cube-delivery cube-slo cube-enroll.timer cube-roles.timer cube-cert.socket cube-cert.timer
    nginx -t
    ;;
  compute)
    check_units ssh sssd cube-agent cube-sessions.timer
    sshd -t
    visudo -c
    ;;
  trust)
    sha256sum /usr/local/share/ca-certificates/cube.crt
    if [[ -f /usr/local/share/cube-join/package.tgz ]]; then
      tar -xOf /usr/local/share/cube-join/package.tgz cube.crt | sha256sum
    fi
    ;;
  usage)
    path=$(docker volume inspect usage_data --format '{{.Options.device}}')
    test -d "$path"
    printf 'usage_data: %s\n' "$path"
    findmnt -T "$path" -n -o SOURCE,TARGET
    ;;
  *) echo "usage: $0 before|portal|compute|trust|usage" >&2; exit 2 ;;
esac
