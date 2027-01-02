
import ctypes
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

class POINT(ctypes.Structure):
    _fields_ = [
        ("x", wintypes.LONG),
        ("y", wintypes.LONG)
    ]

class MSLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [
        ("pt", POINT),
        ("mouseData", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t)
    ]

WH_MOUSE_LL = 14

WM_MOUSEMOVE = 0x0200
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_RBUTTONDOWN = 0x0204
WM_RBUTTONUP = 0x0205
WM_MOUSEWHEEL = 0x020A

events = {
    WM_MOUSEMOVE: "MOVIMIENTO",
    WM_LBUTTONDOWN: "IZQUIERDO PRESIONADO",
    WM_LBUTTONUP: "IZQUIERDO LIBERADO",
    WM_RBUTTONDOWN: "DERECHO PRESIONADO",
    WM_RBUTTONUP: "DERECHO LIBERADO",
    WM_MOUSEWHEEL: "RUEDA"
}

CALLBACK = ctypes.WINFUNCTYPE(
    ctypes.c_ssize_t,
    ctypes.c_int,
    wintypes.WPARAM,
    wintypes.LPARAM
)

kernel32.GetModuleHandleW.restype = ctypes.c_void_p
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]

user32.SetWindowsHookExW.restype = ctypes.c_void_p
user32.SetWindowsHookExW.argtypes = [
    ctypes.c_int,
    CALLBACK,
    ctypes.c_void_p,
    wintypes.DWORD
]

user32.CallNextHookEx.restype = ctypes.c_ssize_t
user32.UnhookWindowsHookEx.restype = wintypes.BOOL

@CALLBACK
def hook(code, wparam, lparam):
    if code >= 0 and wparam in events:
        data = ctypes.cast(
            lparam,
            ctypes.POINTER(MSLLHOOKSTRUCT)
        ).contents

        print(
            events[wparam],
            f"X={data.pt.x}",
            f"Y={data.pt.y}"
        )

    return user32.CallNextHookEx(
        None, code, wparam, lparam
    )

module = kernel32.GetModuleHandleW(None)

if not module:
    raise ctypes.WinError(ctypes.get_last_error())

handle = user32.SetWindowsHookExW(
    WH_MOUSE_LL,
    hook,
    module,
    0
)

if not handle:
    raise ctypes.WinError(ctypes.get_last_error())

print("CodePen: captura activa.")

msg = wintypes.MSG()

try:
    while True:
        result = user32.GetMessageW(
            ctypes.byref(msg), None, 0, 0
        )

        if result <= 0:
            break

        user32.TranslateMessage(ctypes.byref(msg))
        user32.DispatchMessageW(ctypes.byref(msg))

except KeyboardInterrupt:
    print("\nInterrumpiendo captura...")

finally:
    user32.UnhookWindowsHookEx(handle)
    print("Captura finalizada.")
