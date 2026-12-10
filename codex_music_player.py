
#!/data/data/com.termux/files/usr/bin/python3
"""CodeXBD Music Player - Terminal Golden Triangle Audio Visualizer."""

import json
import math
import os
import shutil
import subprocess
import sys
import time
import numpy as np

# Golden & Warm Theme Palette
GOLD = "\033[38;5;220m"
BRIGHT_GOLD = "\033[38;5;226m"
AMBER = "\033[38;5;214m"
BRONZE = "\033[38;5;178m"
CREAM = "\033[38;5;229m"
SOFT_WHITE = "\033[38;5;255m"
DIM_GOLD = "\033[38;5;136m"
BOLD = "\033[1m"
RESET = "\033[0m"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"

APP_NAME = "CodeXBD Music Player"
DEV_NAME = "Khokon Talukdar"


def format_time(seconds):
    if seconds is None or seconds < 0 or math.isnan(seconds):
        return "--:--"
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"


def get_media_duration(filepath):
    try:
        output = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "quiet",
                "-print_format",
                "json",
                "-show_format",
                filepath,
            ],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        data = json.loads(output)
        duration = float(data.get("format", {}).get("duration", 0.0))
        return duration if duration > 0 else None
    except Exception:
        return None


def trim_text(text, max_len):
    if max_len <= 1:
        return ""
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "~"


def print_menu_header(track_count):
    cols, _ = shutil.get_terminal_size((80, 24))
    width = max(46, min(cols - 2, 74))
    inner = width - 2
    pulse_icon = ["✦", "◈", "❖", "✦"][int(time.time() * 4) % 4]

    title_line = f"  {pulse_icon} {APP_NAME.upper()}  //  TRIANGLE VISUALIZER  {pulse_icon}"
    dev_line = f"  DEV: {DEV_NAME.upper()}  •  AUTO-NEXT READY"
    lib_line = f" MEDIA LIBRARY [TRACKS: {track_count:02d}]"

    print(f"\n{BOLD}{BRIGHT_GOLD}╔{'═' * inner}╗{RESET}")
    print(f"{BOLD}{GOLD}║{BRIGHT_GOLD}{trim_text(title_line, inner).ljust(inner)}{GOLD}║{RESET}")
    print(f"{GOLD}║{BRONZE}{trim_text(dev_line, inner).ljust(inner)}{GOLD}║{RESET}")
    print(f"{BOLD}{BRIGHT_GOLD}╚{'═' * inner}╝{RESET}")
    print(f"{BOLD}{GOLD}┌{'─' * inner}┐{RESET}")
    print(f"{BOLD}{GOLD}│{CREAM}{trim_text(lib_line, inner).ljust(inner)}{GOLD}│{RESET}")
    print(f"{BOLD}{GOLD}└{'─' * inner}┘{RESET}\n")


def get_media_files():
    search_dirs = [
        os.path.expanduser("~/storage/shared/Music"),
        os.path.expanduser("~/storage/shared/Download"),
        os.path.expanduser("~/storage/shared/Movies"),
    ]
    extensions = (".mp3", ".m4a", ".wav", ".ogg", ".mp4", ".mkv", ".webm")
    files = []

    for directory in search_dirs:
        if os.path.exists(directory):
            for root, _, filenames in os.walk(directory):
                for filename in filenames:
                    if filename.lower().endswith(extensions):
                        files.append(os.path.join(root, filename))

    return sorted(files)


def draw_line(grid, x0, y0, x1, y1, char):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0

    while True:
        if 0 <= y0 < height and 0 <= x0 < width:
            grid[y0][x0] = char
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def stamp_animated_logo(grid, cx, cy, bass, mid):
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    spark = ["✦", "◆", "★", "◈"][int(time.time() * 10) % 4]
    badge = f"{spark} CodeXBD {spark}"
    if bass > 0.65:
        badge = f"[{badge}]"

    start_x = cx - (len(badge) // 2)
    row_y = cy + int(mid * 2) - 1

    if 0 <= row_y < height:
        for idx, ch in enumerate(badge):
            px = start_x + idx
            if 0 <= px < width:
                grid[row_y][px] = f"\x00LOGO:{ch}\x01"


def render_stage(bass, mid, angle_offset, title, elapsed, duration, track_idx, total_tracks, loop_all):
    cols, rows = shutil.get_terminal_size((80, 24))
    height = max(12, rows - 8)
    width = max(42, cols - 2)
    grid = [[" " for _ in range(width)] for _ in range(height)]

    cx = width // 2
    cy = height // 2

    max_r = min(width * 0.42, height * 0.85)
    base_r = max_r * 0.45
    pulse_r = base_r + bass * (max_r * 0.52)

    pts_outer = []
    for i in range(3):
        ang = -math.pi / 2 + angle_offset + (i * 2 * math.pi / 3)
        px = int(cx + math.cos(ang) * pulse_r)
        py = int(cy + math.sin(ang) * pulse_r * 0.52)
        pts_outer.append((px, py))

    for i in range(3):
        p1 = pts_outer[i]
        p2 = pts_outer[(i + 1) % 3]
        draw_line(grid, p1[0], p1[1], p2[0], p2[1], "▲")

    inner_r = pulse_r * (0.45 + mid * 0.35)
    pts_inner = []
    for i in range(3):
        ang = math.pi / 2 - angle_offset + (i * 2 * math.pi / 3)
        px = int(cx + math.cos(ang) * inner_r)
        py = int(cy + math.sin(ang) * inner_r * 0.52)
        pts_inner.append((px, py))

    for i in range(3):
        p1 = pts_inner[i]
        p2 = pts_inner[(i + 1) % 3]
        draw_line(grid, p1[0], p1[1], p2[0], p2[1], "✦")

    stamp_animated_logo(grid, cx, cy, bass, mid)

    mode_lbl = "LOOP" if loop_all else "AUTO"
    track_badge = f"[{track_idx + 1}/{total_tracks} | {mode_lbl}]"
    song_display = trim_text(title, max(10, width - len(track_badge) - 28))
    logo_pulse = "◆" if int(time.time() * 6) % 2 == 0 else "◇"

    top_line_1 = f"{BOLD}{BRIGHT_GOLD}╔═ {logo_pulse} {APP_NAME.upper()} {GOLD}{'═' * max(2, width - len(APP_NAME) - 8)}╗{RESET}"
    top_line_2 = f"{BOLD}{GOLD}║ {CREAM}NOW PLAYING: {SOFT_WHITE}{song_display} {AMBER}{track_badge}{RESET}"

    output = ["\033[H", top_line_1, top_line_2]

    for row in grid:
        line_str = "".join(row)
        if "▲" in line_str:
            line_str = line_str.replace("▲", f"{BOLD}{BRIGHT_GOLD}▲{RESET}")
        if "✦" in line_str:
            line_str = line_str.replace("✦", f"{AMBER}✦{RESET}")
        if "\x00LOGO:" in line_str:
            while "\x00LOGO:" in line_str and "\x01" in line_str:
                s_idx = line_str.index("\x00LOGO:")
                e_idx = line_str.index("\x01", s_idx)
                ch = line_str[s_idx + 6 : e_idx]
                color = BRIGHT_GOLD if bass > 0.45 else GOLD
                line_str = line_str[:s_idx] + f"{BOLD}{color}{ch}{RESET}" + line_str[e_idx + 1 :]
        output.append(line_str)

    bar_width = max(16, min(width - 26, 46))
    wave_chars = ["░", "▒", "▓", "█"]
    anim_head = wave_chars[int(time.time() * 12) % len(wave_chars)]

    if duration and duration > 0:
        ratio = min(1.0, max(0.0, elapsed / duration))
        pct = int(ratio * 100)
        filled = int(round(ratio * bar_width))
        if filled >= bar_width:
            bar_str = f"{BRIGHT_GOLD}{'█' * bar_width}{RESET}"
        elif filled > 0:
            bar_str = (
                f"{BOLD}{BRIGHT_GOLD}{'━' * max(0, filled - 1)}"
                f"{AMBER}{anim_head}{RESET}"
                f"{DIM_GOLD}{'─' * max(0, bar_width - filled)}{RESET}"
            )
        else:
            bar_str = f"{AMBER}{anim_head}{RESET}{DIM_GOLD}{'─' * max(0, bar_width - 1)}{RESET}"
        time_info = f"{CREAM}{format_time(elapsed)}{BRONZE}/{CREAM}{format_time(duration)} {BRIGHT_GOLD}({pct}%){RESET}"
    else:
        pos = int(time.time() * 10) % bar_width
        bar_cells = [f"{DIM_GOLD}─{RESET}" for _ in range(bar_width)]
        bar_cells[pos] = f"{BOLD}{BRIGHT_GOLD}{anim_head}{RESET}"
        bar_str = "".join(bar_cells)
        time_info = f"{CREAM}{format_time(elapsed)} {AMBER}[LIVE]{RESET}"

    prog_line = f"{BOLD}{GOLD}PROGRESS {AMBER}[{bar_str}{AMBER}] {time_info}"
    foot_line = f"{BRONZE}{APP_NAME}  •  DEV: {DEV_NAME}  •  [CTRL+C: STOP]{RESET}"

    output.append(prog_line)
    output.append(foot_line)
    sys.stdout.write("\n".join(output))
    sys.stdout.flush()


def play_single_track(filepath, track_idx, total_tracks, loop_all):
    title = os.path.basename(filepath)
    duration = get_media_duration(filepath)
    rate = 22050
    fps = 24
    chunk_samples = rate // fps

    mpv_proc = subprocess.Popen(
        ["mpv", "--no-video", "--really-quiet", filepath],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    ffmpeg_proc = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "quiet",
            "-i",
            filepath,
            "-f",
            "s16le",
            "-ac",
            "1",
            "-ar",
            str(rate),
            "-",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )

    sys.stdout.write(HIDE_CURSOR + "\033[2J")
    angle = 0.0
    start_time = time.time()
    frame_idx = 0
    user_stopped = False

    try:
        while mpv_proc.poll() is None:
            raw = ffmpeg_proc.stdout.read(chunk_samples * 2)
            if not raw or len(raw) < chunk_samples * 2:
                break

            samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            fft = np.abs(np.fft.rfft(samples))

            bass = min(1.0, float(np.mean(fft[1:12])) / 35.0)
            mid = min(1.0, float(np.mean(fft[12:50])) / 18.0)

            angle += 0.03 + mid * 0.12
            elapsed = time.time() - start_time
            render_stage(bass, mid, angle, title, elapsed, duration, track_idx, total_tracks, loop_all)

            frame_idx += 1
            target_time = start_time + (frame_idx / fps)
            sleep_time = target_time - time.time()
            if sleep_time > 0:
                time.sleep(sleep_time)

        mpv_proc.wait(timeout=2)
    except KeyboardInterrupt:
        user_stopped = True
    except subprocess.TimeoutExpired:
        pass
    finally:
        mpv_proc.terminate()
        ffmpeg_proc.terminate()
        sys.stdout.write(SHOW_CURSOR + "\033[2J\033[H")

    return not user_stopped


def play_playlist(files, start_index, loop_all=False):
    total = len(files)
    idx = start_index

    while True:
        completed = play_single_track(files[idx], idx, total, loop_all)
        if not completed:
            print(f"{GOLD}✦ Playback stopped.{RESET}")
            break

        idx += 1
        if idx >= total:
            if loop_all:
                idx = 0
                print(f"{GOLD}✦ Restarting playlist...{RESET}")
                time.sleep(0.7)
            else:
                print(f"{GOLD}✦ Playlist finished.{RESET}")
                break
        else:
            next_name = trim_text(os.path.basename(files[idx]), 45)
            print(f"{AMBER}► Next track: {CREAM}{next_name}{RESET}")
            time.sleep(0.5)


def main():
    os.system("clear")
    files = get_media_files()
    if not files:
        print_menu_header(0)
        print(f"{AMBER}No audio/video files found in Music, Download, or Movies.{RESET}")
        print(f"{CREAM}Run 'termux-setup-storage' to grant storage permission.{RESET}")
        return

    shown_files = files[:30]
    print_menu_header(len(shown_files))

    cols, _ = shutil.get_terminal_size((80, 24))
    name_limit = max(24, cols - 10)

    for idx, filepath in enumerate(shown_files, 1):
        fname = trim_text(os.path.basename(filepath), name_limit)
        print(f"  {BOLD}{GOLD}{idx:2d}){RESET} {CREAM}{fname}{RESET}")

    print(f"\n  {BOLD}{GOLD}a){RESET} {CREAM}Play All from #1 (Loop Mode){RESET}")
    print(f"  {AMBER}q){RESET} {CREAM}Exit{RESET}")
    prompt_str = f"\n{BOLD}{GOLD}CodeXBD{AMBER}:{CREAM}/player {BRIGHT_GOLD}▸ Select track or 'a': {RESET}"
    choice = input(prompt_str).strip()

    if choice.lower() == "q":
        return
    if choice.lower() == "a":
        play_playlist(shown_files, 0, loop_all=True)
    elif choice.isdigit() and 1 <= int(choice) <= len(shown_files):
        play_playlist(shown_files, int(choice) - 1, loop_all=False)
    else:
        print(f"{AMBER}Invalid selection.{RESET}")


if __name__ == "__main__":
    main()
