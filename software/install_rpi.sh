#!/usr/bin/env bash
set -e

echo "=== AeroScope-256 Raspberry Pi 4 Kurulumu ==="
sudo apt-get update
sudo apt-get install -y gcc make python3-pip python3-venv python3-rpi.gpio python3-opencv

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "[1/3] C /dev/gpiomem paralel R-2R surucusu derleniyor..."
make clean && make

echo "[2/3] Python bagimliliklari kuruluyor..."
python3 -m venv --system-site-packages venv
source venv/bin/activate
pip install --upgrade pip
pip install flask numpy Pillow

echo "[3/3] Otomatik baslatma servisi (systemd) yukleniyor..."
sudo cp oscilloscope-monitor.service /etc/systemd/system/aeroscope256.service
sudo sed -i "s|__APP_DIR__|$SCRIPT_DIR|g" /etc/systemd/system/aeroscope256.service
sudo sed -i "s|__USER__|$USER|g" /etc/systemd/system/aeroscope256.service
sudo systemctl daemon-reload
sudo systemctl enable aeroscope256.service
sudo systemctl restart aeroscope256.service

echo ""
echo "Kurulum tamam! Tarayicidan ac: http://$(hostname -I | awk '{print $1}'):5000"
