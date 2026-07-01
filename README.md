# Taipo

Offline-first voice typing. Hold a hotkey, speak, and text is typed directly into any focused app.

Hold a hotkey, speak, and the transcribed text is typed directly into
whatever app currently has focus — no copy-paste, no switching windows.

## Project status

Early development — V0.1 (proving the core loop).

## Quick start (development)

```bash
git clone https://github.com/YOUR_USERNAME/taipo.git
cd taipo
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[wayland]"   # Linux Wayland: include evdev for global hotkeys
cp taipo_settings.json.example taipo_settings.json
taipo
```

Replace `YOUR_USERNAME` with your GitHub username after creating the remote repository.

## Installation

### System dependencies

**Linux (Wayland):** Requires additional packages for global key capture and text injection:

```bash
# Automated setup (recommended)
./scripts/setup-wayland.sh
source .venv/bin/activate
# export YDOTOOL_SOCKET=/tmp/.ydotool_socket
taipo


# Or manual setup:
# Install ydotool client + daemon for text injection on Wayland
sudo apt install ydotool ydotoold

# Start the daemon (socket owned by your user so ydotool can connect)
sudo pkill ydotoold 2>/dev/null || true
sudo rm -f /tmp/.ydotool_socket
sudo ydotoold --socket-path=/tmp/.ydotool_socket --socket-own=$(id -u):$(id -g) &
# Ubuntu 0.1.8 may still create a root-owned socket — fix it:
sudo chown $USER:$USER /tmp/.ydotool_socket
ls -la /tmp/.ydotool_socket  # should show your username, not root

# Tell the ydotool client where to connect (add to ~/.profile)
export YDOTOOL_SOCKET=/tmp/.ydotool_socket

# Install evdev for global hotkey detection on Wayland
pip install taipo[wayland]

# Add your user to the input group to access /dev/input/ devices
sudo usermod -aG input $USER
```

**Important for Wayland:** After adding yourself to the `input` group, log out and log back in for the change to take effect. Without this, the hotkey listener won't have permission to read keyboard events system-wide.

**Linux (X11), Windows, macOS:** No additional system dependencies — `pynput` handles everything natively.

### Python package

```bash
pip install taipo
```

Or for development:

```bash
pip install -e .
```

## Usage

1. Start Taipo:
   ```bash
   taipo
   ```
2. Hold the configured hotkey (default: left Ctrl) and speak.
3. Release the hotkey — the transcription is typed into the focused app.

## Configuration

Copy `taipo_settings.json.example` to `taipo_settings.json` on first run (or let
Taipo create it). Settings are stored locally and are not committed to git.

The hotkey binding can be changed from the Dashboard UI.

## License

MIT — see [LICENSE](LICENSE).
