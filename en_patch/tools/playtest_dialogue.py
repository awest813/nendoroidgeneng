"""Capture live opening cutscene dialogue in PPSSPP (background-safe PostMessage + PrintWindow)."""
import sys, time, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from playtest_newgame import PPSSPP, ISO, OUT_DIR, find_ppsspp_hwnd, send_key, capture_hwnd, VK_X, VK_SPACE, VK_LEFT, VK_RIGHT

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen([str(PPSSPP), str(ISO)])
    try:
        hwnd = None
        for _ in range(40):
            hwnd = find_ppsspp_hwnd(proc.pid)
            if hwnd: break
            time.sleep(0.25)
        assert hwnd
        # 1. Dismiss system data prompt: No -> Yes ("Finish media check?")
        time.sleep(4.0)
        send_key(hwnd, VK_X, after=1.5)
        send_key(hwnd, VK_X, after=2.0)
        # 2. Wait through Boot Notice + Bandai Namco + Copyright + Title Fade-in
        time.sleep(13.0)
        # 3. Press Start/X on PRESS START BUTTON
        send_key(hwnd, VK_X, after=1.5)
        capture_hwnd(hwnd, OUT_DIR / "live_01_menu_default.png")
        # 4. Press X to select default (New Game!)
        send_key(hwnd, VK_X, after=5.0)
        capture_hwnd(hwnd, OUT_DIR / "live_02_scene_1.png")
        # 5. Advance through intro + opening dialogue lines (press X every 2.5s)
        for i in range(3, 19):
            send_key(hwnd, VK_X, after=2.5)
            if i >= 12:
                capture_hwnd(hwnd, OUT_DIR / f"dlg_{i-11:02d}.png")
    finally:
        proc.terminate()
        try: proc.wait(timeout=5)
        except subprocess.TimeoutExpired: proc.kill()
    print("Live opening dialogue capture complete!")

if __name__ == "__main__":
    main()
