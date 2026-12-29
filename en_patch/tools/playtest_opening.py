"""Automated PPSSPP playtest of the opening sequence of Nendoroid Generation [EN]."""
import ctypes
import subprocess
import time
from pathlib import Path
from PIL import ImageGrab

PPSSPP = Path(r"C:\Users\allen\Downloads\PPSSPPGold\PPSSPPWindows64.exe")
ISO = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)\Nendoroid Generation (Japan) [EN].iso")
OUT_DIR = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)\en_patch\playtest_shots")

user32 = ctypes.windll.user32

# Virtual key codes
VK_SPACE = 0x20
VK_RETURN = 0x0D
VK_X = 0x58      # Circle (Confirm in JP PSP)
VK_Z = 0x5A      # Cross
VK_LEFT = 0x25
VK_RIGHT = 0x27
VK_DOWN = 0x28
VK_UP = 0x26
VK_F12 = 0x7B    # PPSSPP screenshot

KEYEVENTF_KEYUP = 0x0002


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


def find_ppsspp_hwnd(pid: int):
    found = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def cb(hwnd, _lp):
        if user32.IsWindowVisible(hwnd):
            wpid = ctypes.c_ulong()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
            if wpid.value == pid:
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    found.append(hwnd)
        return True

    user32.EnumWindows(WNDENUMPROC(cb), 0)
    return found[0] if found else None


def tap_key(vk: int, hold: float = 0.12, after: float = 0.6) -> None:
    scan = user32.MapVirtualKeyW(vk, 0)
    user32.keybd_event(vk, scan, 0, 0)
    time.sleep(hold)
    user32.keybd_event(vk, scan, KEYEVENTF_KEYUP, 0)
    time.sleep(after)


def grab_window(hwnd, out_path: Path) -> None:
    rect = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    img = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom))
    img.save(out_path)
    print(f"Captured {out_path.name} ({img.size})")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen([str(PPSSPP), str(ISO)])
    hwnd = None
    try:
        for _ in range(40):
            hwnd = find_ppsspp_hwnd(proc.pid)
            if hwnd:
                break
            time.sleep(0.25)
        if not hwnd:
            raise RuntimeError("PPSSPP window did not appear")

        user32.SetForegroundWindow(hwnd)
        time.sleep(4.5)
        # System data prompt ("Create system data? Yes / No" - defaults to No): press Left -> X (Yes)
        tap_key(VK_LEFT, after=0.5)
        tap_key(VK_X, after=2.5)
        # Confirm "System data created" -> X
        tap_key(VK_X, after=2.5)
        grab_window(hwnd, OUT_DIR / "01_boot_notice.png")

        # Wait/skip through logos & OP movie to reach Title Screen
        time.sleep(3.5)
        tap_key(VK_SPACE, after=1.5)
        tap_key(VK_X, after=1.5)
        tap_key(VK_SPACE, after=1.5)
        tap_key(VK_X, after=1.5)
        tap_key(VK_SPACE, after=2.0)
        grab_window(hwnd, OUT_DIR / "02_title_screen.png")

        # Open Title Menu (Space / X)
        tap_key(VK_SPACE, after=1.2)
        tap_key(VK_X, after=1.5)
        grab_window(hwnd, OUT_DIR / "03_title_menu.png")

        # Select New Game (X)
        tap_key(VK_X, after=2.5)
        grab_window(hwnd, OUT_DIR / "04_opening_1.png")

        # Advance through opening dialogue lines
        for idx in range(5, 11):
            tap_key(VK_X, after=2.2)
            grab_window(hwnd, OUT_DIR / f"{idx:02d}_opening_{idx-3}.png")

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
    print("Playtest capture complete!")


if __name__ == "__main__":
    main()
