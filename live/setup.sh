#!/usr/bin/env bash
# One-time install on an Ubuntu/Debian VPS (2 GB of memory or more): bash setup.sh
set -euo pipefail
cd "$(dirname "$0")"
VERSION=v8.2.1
COMMIT=b3e2d0dca4147ae37dc38ffa28d271adf0707097

sudo apt-get update
sudo apt-get install -y build-essential git curl pkg-config libssl-dev
command -v uv >/dev/null || [ -x "$HOME/.local/bin/uv" ] || curl -LsSf https://astral.sh/uv/install.sh | sh
[ -x "$HOME/.cargo/bin/rustup" ] || curl -fsSL https://sh.rustup.rs | sh -s -- -y --profile minimal
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"

[ -d passivbot ] || git clone --depth 1 --branch "$VERSION" https://github.com/enarjord/passivbot.git passivbot
[ "$(git -C passivbot rev-parse HEAD)" = "$COMMIT" ] || { echo "passivbot/ is not $VERSION; delete that folder and run again"; exit 1; }
git -C passivbot apply --reverse --check ../okx.patch 2>/dev/null || git -C passivbot apply ../okx.patch

cd passivbot
[ -d venv ] || uv venv --seed --python 3.12 venv
venv/bin/python -m pip install -e .
# Passivbot only starts with a Rust part it built itself. Do that now, while the compiler is on PATH.
venv/bin/python -c "import sys; sys.path.insert(0, 'src'); import rust_utils; rust_utils.check_and_maybe_compile()"
venv/bin/python -c "import passivbot_rust"
cd ..

[ -f .env ] || cp .env.example .env
chmod 600 .env

# A service keeps the bot running after VS Code is closed and after a reboot.
sudo tee /etc/systemd/system/cold-okx.service >/dev/null <<UNIT
[Unit]
Description=Cold Process copy on OKX
After=network-online.target
Wants=network-online.target
StartLimitIntervalSec=0

[Service]
User=$(id -un)
WorkingDirectory=$PWD
ExecStart=$PWD/passivbot/venv/bin/python $PWD/run.py start
Environment=PYTHONUNBUFFERED=1
Environment=PATH=$PATH
Restart=always
RestartSec=60
KillSignal=SIGINT
TimeoutStopSec=90

[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
echo "Installed. Next: put your OKX keys in .env, then run the task '2 Check'."
