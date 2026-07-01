#!/usr/bin/env bash
# One-time Wayland setup for Taipo: ydotoold daemon + socket permissions.
set -euo pipefail

SOCKET_PATH="${YDOTOOL_SOCKET:-/tmp/.ydotool_socket}"
UID_NUM="$(id -u)"
GID_NUM="$(id -g)"
USER_NAME="$(id -un)"

if ! command -v ydotool >/dev/null; then
  pkexec apt-get install -y ydotool
fi

if ! command -v ydotoold >/dev/null; then
  pkexec apt-get install -y ydotoold
fi

pkexec pkill ydotoold 2>/dev/null || true
pkexec rm -f "$SOCKET_PATH"
pkexec bash -c "ydotoold --socket-path=$SOCKET_PATH --socket-own=${UID_NUM}:${GID_NUM} &"
sleep 1

# Ubuntu's ydotoold 0.1.8 leaves the socket owned by root; fix permissions.
if [[ -e "$SOCKET_PATH" ]] && [[ ! -w "$SOCKET_PATH" ]]; then
  pkexec chown "${USER_NAME}:${USER_NAME}" "$SOCKET_PATH"
  pkexec chmod 600 "$SOCKET_PATH"
fi

export YDOTOOL_SOCKET="$SOCKET_PATH"
if ! grep -q "YDOTOOL_SOCKET=$SOCKET_PATH" "$HOME/.profile" 2>/dev/null; then
  echo "export YDOTOOL_SOCKET=$SOCKET_PATH" >> "$HOME/.profile"
fi

echo "Socket permissions:"
ls -la "$SOCKET_PATH"
echo "Testing ydotool..."
ydotool type -- "Taipo setup OK"
echo "Wayland text injection is ready."
