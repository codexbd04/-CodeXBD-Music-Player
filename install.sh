
#!/data/data/com.termux/files/usr/bin/bash
set -e

REPO_RAW_URL="https://raw.githubusercontent.com/codex1971/CodeXBD-Music-Player/main/codex_music_player.py"
BIN_PATH="$PREFIX/bin/codex-music"

echo "Installing dependencies for CodeXBD Music Player..."
pkg update -y && pkg install -y python mpv ffmpeg python-numpy curl

echo "Downloading CodeXBD Music Player..."
curl -fsSL "$REPO_RAW_URL" -o "$BIN_PATH"
chmod +x "$BIN_PATH"

hash -r 2>/dev/null || true
echo "Installation complete! Run 'codex-music' to start."
