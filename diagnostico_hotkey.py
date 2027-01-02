
import ctypes
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)

user32.RegisterHotKey.argtypes = [
    wintypes.HWND,
    ctypes.c_int,
    wintypes.UINT,
    wintypes.UINT
]
user32.RegisterHotKey.restype = wintypes.BOOL

user32.UnregisterHotKey.argtypes = [
    wintypes.HWND,
    ctypes.c_int
]
user32.UnregisterHotKey.restype = wintypes.BOOL

MOD_CONTROL = 0x0002
MOD_ALT = 0x0001
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000

combinations = [
    ("CTRL + ALT + F11", MOD_CONTROL | MOD_ALT | MOD_NOREPEAT, 0x7A),
    ("CTRL + SHIFT + F11", MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, 0x7A),
    ("CTRL + ALT + PAUSE", MOD_CONTROL | MOD_ALT | MOD_NOREPEAT, 0x13),
    ("CTRL + SHIFT + PAUSE", MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, 0x13),
]

print("\n===== CODEPEN HOTKEY DIAGNOSTIC =====")

for index, (name, modifiers, key) in enumerate(combinations, 1):
    ctypes.set_last_error(0)

    success = user32.RegisterHotKey(
        None,
        index,
        modifiers,
        key
    )

    if success:
        print(f"[DISPONIBLE] {name}")

        user32.UnregisterHotKey(None, index)

    else:
        error = ctypes.get_last_error()

        print(f"[RECHAZADA] {name}")
        print(f"Código Windows: {error}")

print("\nDiagnóstico finalizado.")
