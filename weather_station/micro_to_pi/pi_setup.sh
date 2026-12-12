#!/usr/bin/env bash
# One-time root setup on the Raspberry Pi. Run from this folder as:  sudo bash pi_setup.sh
# Installs Docker, starts InfluxDB + Grafana, and installs the bridge as a boot service.
set -euo pipefail

USER_NAME="${SUDO_USER:-$(logname)}"
HOME_DIR="$(getent passwd "$USER_NAME" | cut -d: -f6)"
APP_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "== Docker"
if ! command -v docker >/dev/null; then
    apt-get update
    apt-get install -y docker.io docker-compose
fi
systemctl enable --now docker
usermod -aG docker "$USER_NAME"   # use docker without sudo after next login
usermod -aG dialout "$USER_NAME"  # read /dev/ttyACM* (micro:bit serial)

echo "== Python venv for the bridge"
if [ ! -x "$HOME_DIR/mb/bin/python" ]; then
    sudo -u "$USER_NAME" python3 -m venv --system-site-packages "$HOME_DIR/mb"
fi
sudo -u "$USER_NAME" "$HOME_DIR/mb/bin/pip" install -q pyserial requests

echo "== InfluxDB + Grafana"
cd "$APP_DIR"
if docker compose version >/dev/null 2>&1; then DC="docker compose"; else DC="docker-compose"; fi
$DC up -d
$DC ps

echo "== Bridge service"
cat > /etc/systemd/system/microbit-bridge.service <<UNIT
[Unit]
Description=micro:bit USB serial -> InfluxDB bridge
After=docker.service network-online.target
Wants=docker.service

[Service]
User=$USER_NAME
Environment=PYTHONUNBUFFERED=1
ExecStart=$HOME_DIR/mb/bin/python $APP_DIR/bridge.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable microbit-bridge
systemctl restart microbit-bridge
sleep 3
systemctl --no-pager status microbit-bridge | head -12
echo "== Done"
