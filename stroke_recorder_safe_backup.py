
import ctypes as ct
from ctypes import wintypes as wt
import json
import os
import subprocess
import sys
import time
from pathlib import Path


# ============================================================
# CONFIGURACION
# ============================================================

DURATION = 12
WATCHDOG = 18

DEVICE_ID = "VID_3151&PID_3020"

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "trazos_dual.json"

WM_INPUT = 0x00FF
WM_HOTKEY = 0x0312

RID_INPUT = 0x10000003
RIDI_DEVICENAME = 0x20000007
RIDEV_INPUTSINK = 0x100

PM_REMOVE = 0x0001

LEFT_DOWN = 0x0001
LEFT_UP = 0x0002
RIGHT_DOWN = 0x0004
RIGHT_UP = 0x0008

MOVE_ABSOLUTE = 0x0001

WH_MOUSE_LL = 14
HC_ACTION = 0

WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_RBUTTONDOWN = 0x0204
WM_RBUTTONUP = 0x0205
WM_MBUTTONDOWN = 0x0207
WM_MBUTTONUP = 0x0208
WM_MOUSEWHEEL = 0x020A
WM_MOUSEHWHEEL = 0x020E
WM_XBUTTONDOWN = 0x020B
WM_XBUTTONUP = 0x020C

BLOCKED_MESSAGES = {
    WM_LBUTTONDOWN,
    WM_LBUTTONUP,
    WM_RBUTTONDOWN,
    WM_RBUTTONUP,
    WM_MBUTTONDOWN,
    WM_MBUTTONUP,
    WM_XBUTTONDOWN,
    WM_XBUTTONUP,
    WM_MOUSEWHEEL,
    WM_MOUSEHWHEEL,
}

# Ctrl + Shift + F11
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000

VK_F11 = 0x7A
HOTKEY_ID = 1001


def capture():

    user32 = ct.WinDLL("user32", use_last_error=True)
    kernel32 = ct.WinDLL("kernel32", use_last_error=True)

    LRESULT = ct.c_ssize_t

    WNDPROC = ct.WINFUNCTYPE(
        LRESULT,
        wt.HWND,
        wt.UINT,
        wt.WPARAM,
        wt.LPARAM
    )

    HOOKPROC = ct.WINFUNCTYPE(
        LRESULT,
        ct.c_int,
        wt.WPARAM,
        wt.LPARAM
    )

    # ========================================================
    # ESTRUCTURAS WINDOWS
    # ========================================================

    class WNDCLASS(ct.Structure):
        _fields_ = [
            ("style", wt.UINT),
            ("lpfnWndProc", WNDPROC),
            ("cbClsExtra", ct.c_int),
            ("cbWndExtra", ct.c_int),
            ("hInstance", wt.HINSTANCE),
            ("hIcon", wt.HANDLE),
            ("hCursor", wt.HANDLE),
            ("hbrBackground", wt.HANDLE),
            ("lpszMenuName", wt.LPCWSTR),
            ("lpszClassName", wt.LPCWSTR),
        ]

    class RAWINPUTDEVICE(ct.Structure):
        _fields_ = [
            ("usUsagePage", wt.USHORT),
            ("usUsage", wt.USHORT),
            ("dwFlags", wt.DWORD),
            ("hwndTarget", wt.HWND),
        ]

    class RAWINPUTHEADER(ct.Structure):
        _fields_ = [
            ("dwType", wt.DWORD),
            ("dwSize", wt.DWORD),
            ("hDevice", wt.HANDLE),
            ("wParam", wt.WPARAM),
        ]

    class RAWMOUSE(ct.Structure):
        _fields_ = [
            ("usFlags", wt.USHORT),
            ("ulButtons", wt.ULONG),
            ("ulRawButtons", wt.ULONG),
            ("lLastX", wt.LONG),
            ("lLastY", wt.LONG),
            ("ulExtraInformation", wt.ULONG),
        ]

    class RAWINPUT(ct.Structure):
        _fields_ = [
            ("header", RAWINPUTHEADER),
            ("mouse", RAWMOUSE),
        ]

    class MSG(ct.Structure):
        _fields_ = [
            ("hwnd", wt.HWND),
            ("message", wt.UINT),
            ("wParam", wt.WPARAM),
            ("lParam", wt.LPARAM),
            ("time", wt.DWORD),
            ("pt", wt.POINT),
            ("lPrivate", wt.DWORD),
        ]

    # ========================================================
    # API WINDOWS
    # ========================================================

    def api(name, args, result):
        fn = getattr(user32, name)
        fn.argtypes = args
        fn.restype = result
        return fn

    defproc = api(
        "DefWindowProcW",
        [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM],
        LRESULT
    )

    register_class = api(
        "RegisterClassW",
        [ct.POINTER(WNDCLASS)],
        wt.ATOM
    )

    create_window = api(
        "CreateWindowExW",
        [
            wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD,
            ct.c_int, ct.c_int, ct.c_int, ct.c_int,
            wt.HWND, wt.HMENU, wt.HINSTANCE, ct.c_void_p
        ],
        wt.HWND
    )

    register_raw = api(
        "RegisterRawInputDevices",
        [ct.POINTER(RAWINPUTDEVICE), wt.UINT, wt.UINT],
        wt.BOOL
    )

    get_raw = api(
        "GetRawInputData",
        [
            wt.HANDLE, wt.UINT, ct.c_void_p,
            ct.POINTER(wt.UINT), wt.UINT
        ],
        wt.UINT
    )

    get_info = api(
        "GetRawInputDeviceInfoW",
        [
            wt.HANDLE, wt.UINT, ct.c_void_p,
            ct.POINTER(wt.UINT)
        ],
        wt.UINT
    )

    peek = api(
        "PeekMessageW",
        [ct.POINTER(MSG), wt.HWND, wt.UINT, wt.UINT, wt.UINT],
        wt.BOOL
    )

    translate = api(
        "TranslateMessage",
        [ct.POINTER(MSG)],
        wt.BOOL
    )

    dispatch = api(
        "DispatchMessageW",
        [ct.POINTER(MSG)],
        LRESULT
    )

    destroy = api(
        "DestroyWindow",
        [wt.HWND],
        wt.BOOL
    )

    unregister = api(
        "UnregisterClassW",
        [wt.LPCWSTR, wt.HINSTANCE],
        wt.BOOL
    )

    set_hook = api(
        "SetWindowsHookExW",
        [ct.c_int, HOOKPROC, wt.HINSTANCE, wt.DWORD],
        wt.HANDLE
    )

    unhook = api(
        "UnhookWindowsHookEx",
        [wt.HANDLE],
        wt.BOOL
    )

    call_next = api(
        "CallNextHookEx",
        [wt.HANDLE, ct.c_int, wt.WPARAM, wt.LPARAM],
        LRESULT
    )

    register_hotkey = api(
        "RegisterHotKey",
        [wt.HWND, ct.c_int, wt.UINT, wt.UINT],
        wt.BOOL
    )

    unregister_hotkey = api(
        "UnregisterHotKey",
        [wt.HWND, ct.c_int],
        wt.BOOL
    )

    kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
    kernel32.GetModuleHandleW.restype = wt.HINSTANCE

    # ========================================================
    # ESTADO
    # ========================================================

    devices = {}
    strokes = []
    active_stroke = None

    position = {"x": 0, "y": 0}

    absolute_events = 0
    errors = []

    hook_handle = None
    hook_callback = None

    block_active = False
    emergency_used = False
    emergency_requested = False

    hotkey_registered = False
    capture_ready = False

    instance = kernel32.GetModuleHandleW(None)

    # ========================================================
    # IDENTIFICAR DISPOSITIVO
    # ========================================================

    def device_name(handle):

        if handle in devices:
            return devices[handle]

        size = wt.UINT(0)

        result = get_info(
            handle,
            RIDI_DEVICENAME,
            None,
            ct.byref(size)
        )

        if result == 0xFFFFFFFF or not size.value:
            return ""

        buffer = ct.create_unicode_buffer(size.value + 1)
        size.value = len(buffer)

        result = get_info(
            handle,
            RIDI_DEVICENAME,
            buffer,
            ct.byref(size)
        )

        if result == 0xFFFFFFFF:
            return ""

        devices[handle] = buffer.value

        return buffer.value

    # ========================================================
    # REGISTRO DE TRAZOS
    # ========================================================

    def add_point():

        if active_stroke is None:
            return

        elapsed = (
            time.perf_counter() - active_stroke["_start"]
        ) * 1000

        active_stroke["points"].append({
            "t_ms": round(elapsed, 3),
            "x": position["x"],
            "y": position["y"]
        })

    def finish_stroke(reason):

        nonlocal active_stroke

        if active_stroke is None:
            return

        active_stroke["end_reason"] = reason

        active_stroke["duration_ms"] = round(
            (time.perf_counter() - active_stroke["_start"]) * 1000,
            3
        )

        active_stroke.pop("_start")

        strokes.append(active_stroke)
        active_stroke = None

        print("Trazo guardado.", flush=True)

    # ========================================================
    # RAWINPUT
    # ========================================================

    def process_input(raw_handle):

        nonlocal active_stroke, absolute_events

        size = wt.UINT(0)

        result = get_raw(
            raw_handle,
            RID_INPUT,
            None,
            ct.byref(size),
            ct.sizeof(RAWINPUTHEADER)
        )

        if result == 0xFFFFFFFF:
            return

        if size.value < ct.sizeof(RAWINPUT):
            return

        buffer = ct.create_string_buffer(size.value)

        result = get_raw(
            raw_handle,
            RID_INPUT,
            buffer,
            ct.byref(size),
            ct.sizeof(RAWINPUTHEADER)
        )

        if result == 0xFFFFFFFF:
            return

        raw = RAWINPUT.from_buffer_copy(buffer)

        if raw.header.dwType != 0:
            return

        name = device_name(raw.header.hDevice)

        if DEVICE_ID not in name.upper():
            return

        mouse = raw.mouse
        flags = mouse.ulButtons & 0xFFFF

        if mouse.usFlags & MOVE_ABSOLUTE:
            absolute_events += 1
            return

        dx = mouse.lLastX
        dy = mouse.lLastY

        position["x"] += dx
        position["y"] += dy

        if active_stroke is None:

            if flags & LEFT_DOWN:
                input_type = "texto"

            elif flags & RIGHT_DOWN:
                input_type = "gesto"

            else:
                input_type = None

            if input_type:

                active_stroke = {
                    "points": [],
                    "input_type": input_type,
                    "coordinate_system": "global_relative",
                    "_start": time.perf_counter()
                }

                add_point()

                print(
                    f"Inicio de {input_type}: {position}",
                    flush=True
                )

        elif dx or dy:
            add_point()

        if active_stroke is not None:

            input_type = active_stroke["input_type"]

            if input_type == "texto" and flags & LEFT_UP:
                add_point()
                finish_stroke("left_release")

            elif input_type == "gesto" and flags & RIGHT_UP:
                add_point()
                finish_stroke("right_release")

    # ========================================================
    # DESACTIVAR BLOQUEO
    # ========================================================

    def disable_mouse_block():

        nonlocal block_active, hook_handle

        if not block_active:
            return

        block_active = False

        if hook_handle:

            handle = hook_handle
            hook_handle = None

            if not unhook(handle):
                print(
                    "ADVERTENCIA: no se pudo retirar el hook.",
                    flush=True
                )
            else:
                print(
                    "Bloqueo de mouse desactivado.",
                    flush=True
                )

    # ========================================================
    # HOOK DEL MOUSE
    # ========================================================

    @HOOKPROC
    def mouse_hook(code, message, data):

        if code == HC_ACTION and block_active:

            if message in BLOCKED_MESSAGES:
                return 1

        return call_next(
            hook_handle,
            code,
            message,
            data
        )

    hook_callback = mouse_hook

    # ========================================================
    # VENTANA Y TECLA DE EMERGENCIA
    # ========================================================

    @WNDPROC
    def wndproc(hwnd, msg, wp, lp):

        nonlocal emergency_used
        nonlocal emergency_requested

        if msg == WM_INPUT:

            try:
                process_input(lp)

            except Exception as error:
                errors.append(str(error))

            return defproc(hwnd, msg, wp, lp)

        if msg == WM_HOTKEY and wp == HOTKEY_ID:

            emergency_used = True
            emergency_requested = True

            # Primero recuperar el mouse.
            disable_mouse_block()

            # Después cerrar cualquier trazo incompleto.
            finish_stroke("emergency_stop")

            print(
                "\n*** SALIDA DE EMERGENCIA ACTIVADA ***",
                flush=True
            )

            print(
                "Mouse desbloqueado.",
                flush=True
            )

            print(
                "Captura detenida.",
                flush=True
            )

            return 0

        return defproc(hwnd, msg, wp, lp)

    # ========================================================
    # INICIALIZACION
    # ========================================================

    class_name = "CodePenSafeStroke"

    wc = WNDCLASS()
    wc.lpfnWndProc = wndproc
    wc.hInstance = instance
    wc.lpszClassName = class_name

    registered = False
    hwnd = None

    try:

        if not register_class(ct.byref(wc)):
            raise ct.WinError(ct.get_last_error())

        registered = True

        hwnd = create_window(
            0,
            class_name,
            "CodePen Safe",
            0,
            0, 0, 0, 0,
            None,
            None,
            instance,
            None
        )

        if not hwnd:
            raise ct.WinError(ct.get_last_error())

        device = RAWINPUTDEVICE(
            0x01,
            0x02,
            RIDEV_INPUTSINK,
            hwnd
        )

        if not register_raw(
            ct.byref(device),
            1,
            ct.sizeof(RAWINPUTDEVICE)
        ):
            raise ct.WinError(ct.get_last_error())

        if not register_hotkey(
            hwnd,
            HOTKEY_ID,
            MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT,
            VK_F11
        ):
            raise ct.WinError(ct.get_last_error())

        hotkey_registered = True

        hook_handle = set_hook(
            WH_MOUSE_LL,
            hook_callback,
            instance,
            0
        )

        if not hook_handle:
            raise ct.WinError(ct.get_last_error())

        block_active = True
        capture_ready = True

        print("\n===== CODEPEN SAFE STROKE =====")
        print("Captura del PR-03.")
        print("Duracion maxima:", DURATION, "segundos.")
        print("Bloqueo temporal de botones: ACTIVO")
        print("Movimientos del mouse: PERMITIDOS")
        print("Teclado: DISPONIBLE")
        print()
        print("IZQUIERDO: escritura")
        print("DERECHO: gesto")
        print()
        print("SALIDA DE EMERGENCIA:")
        print("CTRL + SHIFT + F11")
        print()
        print("La emergencia detiene y guarda la captura.")
        print(flush=True)

        deadline = time.monotonic() + DURATION

        msg = MSG()

        while (
            time.monotonic() < deadline
            and not emergency_requested
        ):

            for _ in range(64):

                if not peek(
                    ct.byref(msg),
                    None,
                    0,
                    0,
                    PM_REMOVE
                ):
                    break

                translate(ct.byref(msg))
                dispatch(ct.byref(msg))

                if emergency_requested:
                    break

            if errors:
                raise RuntimeError(errors[0])

            time.sleep(0.005)

    finally:

        # Siempre desbloquear primero.
        disable_mouse_block()

        if hotkey_registered and hwnd:
            unregister_hotkey(hwnd, HOTKEY_ID)

        if capture_ready:

            if active_stroke is not None:
                reason = (
                    "emergency_stop"
                    if emergency_requested
                    else "capture_timeout"
                )
                finish_stroke(reason)

            document = {
                "project": "CodePen",
                "device": DEVICE_ID,
                "coordinate_system": "global_relative_mouse_counts",
                "duration_seconds": DURATION,
                "final_position": position,
                "absolute_events_ignored": absolute_events,
                "emergency_used": emergency_used,
                "capture_end_reason": (
                    "emergency_stop"
                    if emergency_requested
                    else "capture_timeout"
                ),
                "mouse_blocking": "temporary_global_button_interception",
                "stroke_count": len(strokes),
                "strokes": strokes
            }

            temporary = OUTPUT.with_suffix(".json.tmp")

            temporary.write_text(
                json.dumps(
                    document,
                    indent=2,
                    ensure_ascii=False
                ),
                encoding="utf-8"
            )

            os.replace(temporary, OUTPUT)

            print("\nTrazos registrados:", len(strokes))
            print("Posicion final:", position)
            print("Emergencia:", emergency_used)
            print("Archivo:", OUTPUT)
            print("Captura finalizada.", flush=True)

        else:
            print(
                "\nInicializacion fallida. "
                "La captura anterior se conserva.",
                flush=True
            )

        if hwnd:
            destroy(hwnd)

        if registered:
            unregister(class_name, instance)


# ============================================================
# SUPERVISOR
# ============================================================

def supervisor():

    print("Supervisor activo.", flush=True)

    process = subprocess.Popen([
        sys.executable,
        __file__,
        "--capture"
    ])

    try:
        return process.wait(timeout=WATCHDOG)

    except subprocess.TimeoutExpired:

        print(
            "WATCHDOG: tiempo maximo alcanzado.",
            flush=True
        )

        process.kill()
        process.wait()

        return 1

    except KeyboardInterrupt:

        print("Cancelacion solicitada.", flush=True)

        process.kill()
        process.wait()

        return 130


if __name__ == "__main__":

    if "--capture" in sys.argv:
        capture()
    else:
        sys.exit(supervisor())
