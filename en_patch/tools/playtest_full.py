"""Comprehensive live PPSSPP playtest capturing EBOOT dialog, Title Logo, Options, and Opening Dialogue."""
import ctypes
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from playtest_newgame import PPSSPP, ISO, find_ppsspp_hwnd, capture_hwnd

OUT_DIR = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)\en_patch\playtest_final")
user32 = ctypes.windll.user32

VK_SPACE = 0x20
VK_X = 0x58      # Circle (Confirm)
VK_Z = 0x5A      # Cross (Cancel)
VK_LEFT = 0x25
VK_RIGHT = 0x27
KEYEVENTF_KEYUP = 0x0002


def tap(hwnd, vk: int, hold: float = 0.14, after: float = 0.8) -> None:
    user32.SetForegroundWindow(hwnd)
    scan = user32.MapVirtualKeyW(vk, 0)
    user32.keybd_event(vk, scan, 0, 0)
    time.sleep(hold)
    user32.keybd_event(vk, scan, KEYEVENTF_KEYUP, 0)
    time.sleep(after)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen([str(PPSSPP), str(ISO)])
    try:
        hwnd = None
        for _ in range(40):
            hwnd = find_ppsspp_hwnd(proc.pid)
            if hwnd:
                break
            time.sleep(0.25)
        assert hwnd, "PPSSPP window not found"

        # 1. Boot EBOOT System Data dialog ("Create new System Data? Yes / No" defaults to No)
        # Press X (No) -> "Cancel storage media check? Yes / No" defaults to No -> Press Left (Yes) -> X
        time.sleep(4.2)
        tap(hwnd, VK_X, after=1.0)
        tap(hwnd, VK_LEFT, after=0.5)
        tap(hwnd, VK_X, after=1.5)

        # 2. Skip through Boot Notice + Logos + Earth movie -> Title Screen with English Logo
        time.sleep(3.5)
        for _ in range(5):
            tap(hwnd, VK_X, after=1.2)
        time.sleep(4.0)
        capture_hwnd(hwnd, OUT_DIR / "final_01_title_logo.png")

        # 3. Press Start/X to open Title Menu -> capture -> press X to start New Game!
        tap(hwnd, VK_X, after=1.5)
        capture_hwnd(hwnd, OUT_DIR / "final_02_title_menu.png")
        tap(hwnd, VK_X, after=8.0)

        # 4. Capture Gumako opening cutscene & live English dialogue boxes!
        for i in range(1, 9):
            capture_hwnd(hwnd, OUT_DIR / f"final_{i+2:02d}_dlg_{i}.png")
            tap(hwnd, VK_X, after=2.4)

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
    print("Full live playtest complete!")


if __name__ == "__main__":
    main()
