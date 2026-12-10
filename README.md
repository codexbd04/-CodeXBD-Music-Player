# CodeXBD Music Player

Terminal golden triangle audio visualizer for Termux with animated playback progress, auto-next playlist support, and storage permission setup.

- **Developer:** Khokon Talukdar
- **Brand:** CodeXBD

## Required Modules & Tools

- **System Packages (`pkg`):** `python`, `mpv`, `ffmpeg` (`ffprobe`), `python-numpy`, `curl`, `git`
- **Python Module:** `numpy`

## Single Command Install & Run (Termux)

```bash
pkg update -y && pkg install -y python mpv ffmpeg python-numpy curl && python3 -c "import numpy" 2>/dev/null || pip install --break-system-packages numpy && ([ -d "$HOME/storage/shared" ] || termux-setup-storage) && curl -fsSL "https://raw.githubusercontent.com/codexbd04/-CodeXBD-Music-Player/main/codex_music_player.py" | tr -d '\r' > "$PREFIX/bin/codex-music" && chmod +x "$PREFIX/bin/codex-music" && hash -r 2>/dev/null || true && python3 "$PREFIX/bin/codex-music"
