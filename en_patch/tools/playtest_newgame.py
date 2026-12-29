"""Non-intrusive PPSSPP playtest of New Game opening dialogue using PostMessage + PrintWindow."""
import ctypes
import subprocess
import time
from pathlib import Path
from PIL import Image

PPSSPP = Path(r"C:\Users\allen\Downloads\PPSSPPGold\PPSSPPWindows64.exe")
ISO = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)\Nendoroid Generation (Japan) [EN].iso")
OUT_DIR = Path(r"c:\Users\allen\Downloads\Nendoroid Generation (Japan)\en_patch\playtest_shots_ng")

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
VK_SPACE = 0x20
VK_X = 0x58      # Circle (Confirm)
VK_LEFT = 0x25
VK_RIGHT = 0x27


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", ctypes.c_uint32), ("biWidth", ctypes.c_int32), ("biHeight", ctypes.c_int32),
        ("biPlanes", ctypes.c_uint16), ("biBitCount", ctypes.c_uint16), ("biCompression", ctypes.c_uint32),
        ("biSizeImage", ctypes.c_uint32), ("biXPelsPerMeter", ctypes.c_int32), ("biYPelsPerMeter", ctypes.c_int32),
        ("biClrUsed", ctypes.c_uint32), ("biClrImportant", ctypes.c_uint32),
    ]


def find_ppsspp_hwnd(pid: int):
    found = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def cb(hwnd, _lp):
        if user32.IsWindowVisible(hwnd):
            wpid = ctypes.c_ulong()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
            if wpid.value == pid and user32.GetWindowTextLengthW(hwnd) > 0:
                found.append(hwnd)
        return True
    user32.EnumWindows(WNDENUMPROC(cb), 0)
    return found[0] if found else None


def send_key(hwnd, vk: int, hold: float = 0.14, after: float = 0.8) -> None:
    scan = user32.MapVirtualKeyW(vk, 0)
    lparam_down = 1 | (scan << 16)
    lparam_up = 1 | (scan << 16) | (1 << 30) | (1 << 31)
    user32.PostMessageW(hwnd, WM_KEYDOWN, vk, lparam_down)
    time.sleep(hold)
    user32.PostMessageW(hwnd, WM_KEYUP, vk, lparam_up)
    time.sleep(after)


def capture_hwnd(hwnd, out_path: Path) -> None:
    rect = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    hwnd_dc = user32.GetWindowDC(hwnd)
    mem_dc = gdi32.CreateCompatibleDC(hwnd_dc)
    bmp = gdi32.CreateCompatibleBitmap(hwnd_dc, w, h)
    gdi32.SelectObject(mem_dc, bmp)
    # PW_RENDERFULLCONTENT = 2 captures hardware-accelerated Direct3D/OpenGL windows even behind other windows
    user32.PrintWindow(hwnd, mem_dc, 2)
    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = -h
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = 0
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mem_dc, bmp, 0, h, buf, ctypes.byref(bmi), 0)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1)
    img.convert("RGB").save(out_path)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem_dc)
    user32.ReleaseDC(hwnd, hwnd_dc)
    print(f"Captured {out_path.name} ({w}x{h})")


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
        assert hwnd
        # Wait through autoload + boot notice + Bandai Namco + copyright + title fade-in
        time.sleep(16.0)
        # Press Space to dismiss PRESS START BUTTON
        send_key(hwnd, VK_SPACE, after=1.5)
        capture_hwnd(hwnd, OUT_DIR / "ng_01_title_menu.png")

        # Title menu defaults to "New Game" — press Circle (X) to start New Game!
        send_key(hwnd, VK_X, after=3.0)
        capture_hwnd(hwnd, OUT_DIR / "ng_02_after_newgame.png")

        # Advance through intro / opening dialogue lines
        for i in range(3, 11):
            send_key(hwnd, VK_X, after=2.8)
            capture_hwnd(hwnd, OUT_DIR / f"ng_{i:02d}_dialogue.png")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
    print("Background-safe New Game playtest complete!")


if __name__ == "__main__":
    main()
