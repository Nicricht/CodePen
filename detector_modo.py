
import ctypes as c
from ctypes import wintypes as w
import subprocess
import sys
import time

DURATION = 15
WATCHDOG = 18
DEVICE_ID = "VID_3151&PID_3020"

def capture():
    u = c.WinDLL("user32", use_last_error=True)
    k = c.WinDLL("kernel32", use_last_error=True)

    LRESULT = c.c_ssize_t
    WM_INPUT = 0x00FF
    RID_INPUT = 0x10000003
    RIDI_DEVICENAME = 0x20000007
    RIDEV_INPUTSINK = 0x100
    PM_REMOVE = 0x0001

    LEFT_DOWN = 0x0001
    LEFT_UP = 0x0002
    RIGHT_DOWN = 0x0004
    RIGHT_UP = 0x0008

    WNDPROC = c.WINFUNCTYPE(
        LRESULT, w.HWND, w.UINT, w.WPARAM, w.LPARAM
    )

    class WNDCLASS(c.Structure):
        _fields_ = [
            ("style", w.UINT),
            ("lpfnWndProc", WNDPROC),
            ("cbClsExtra", c.c_int),
            ("cbWndExtra", c.c_int),
            ("hInstance", w.HINSTANCE),
            ("hIcon", w.HANDLE),
            ("hCursor", w.HANDLE),
            ("hbrBackground", w.HANDLE),
            ("lpszMenuName", w.LPCWSTR),
            ("lpszClassName", w.LPCWSTR),
        ]

    class RAWINPUTDEVICE(c.Structure):
        _fields_ = [
            ("usUsagePage", w.USHORT),
            ("usUsage", w.USHORT),
            ("dwFlags", w.DWORD),
            ("hwndTarget", w.HWND),
        ]

    class RAWINPUTHEADER(c.Structure):
        _fields_ = [
            ("dwType", w.DWORD),
            ("dwSize", w.DWORD),
            ("hDevice", w.HANDLE),
            ("wParam", w.WPARAM),
        ]

    class RAWMOUSE(c.Structure):
        _fields_ = [
            ("usFlags", w.USHORT),
            ("ulButtons", w.ULONG),
            ("ulRawButtons", w.ULONG),
            ("lLastX", w.LONG),
            ("lLastY", w.LONG),
            ("ulExtraInformation", w.ULONG),
        ]

    class RAWINPUT(c.Structure):
        _fields_ = [
            ("header", RAWINPUTHEADER),
            ("mouse", RAWMOUSE),
        ]

    class MSG(c.Structure):
        _fields_ = [
            ("hwnd", w.HWND),
            ("message", w.UINT),
            ("wParam", w.WPARAM),
            ("lParam", w.LPARAM),
            ("time", w.DWORD),
            ("pt", w.POINT),
            ("lPrivate", w.DWORD),
        ]

    def api(name, args, result):
        fn = getattr(u, name)
        fn.argtypes = args
        fn.restype = result
        return fn

    defproc = api(
        "DefWindowProcW",
        [w.HWND, w.UINT, w.WPARAM, w.LPARAM],
        LRESULT
    )

    register_class = api(
        "RegisterClassW",
        [c.POINTER(WNDCLASS)], w.ATOM
    )

    create_window = api(
        "CreateWindowExW",
        [
            w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD,
            c.c_int, c.c_int, c.c_int, c.c_int,
            w.HWND, w.HMENU, w.HINSTANCE, c.c_void_p
        ],
        w.HWND
    )

    register_raw = api(
        "RegisterRawInputDevices",
        [c.POINTER(RAWINPUTDEVICE), w.UINT, w.UINT],
        w.BOOL
    )

    get_raw = api(
        "GetRawInputData",
        [w.HANDLE, w.UINT, c.c_void_p,
         c.POINTER(w.UINT), w.UINT],
        w.UINT
    )

    get_info = api(
        "GetRawInputDeviceInfoW",
        [w.HANDLE, w.UINT, c.c_void_p,
         c.POINTER(w.UINT)],
        w.UINT
    )

    peek = api(
        "PeekMessageW",
        [c.POINTER(MSG), w.HWND, w.UINT, w.UINT, w.UINT],
        w.BOOL
    )

    translate = api(
        "TranslateMessage", [c.POINTER(MSG)], w.BOOL
    )

    dispatch = api(
        "DispatchMessageW", [c.POINTER(MSG)], LRESULT
    )

    destroy = api(
        "DestroyWindow", [w.HWND], w.BOOL
    )

    unregister = api(
        "UnregisterClassW",
        [w.LPCWSTR, w.HINSTANCE], w.BOOL
    )

    k.GetModuleHandleW.argtypes = [w.LPCWSTR]
    k.GetModuleHandleW.restype = w.HINSTANCE

    devices = {}
    statistics = {}

    buttons = {"left": False, "right": False}

    state = {
        "both_since": None,
        "activated": False,
        "mode": "NAVEGACION"
    }

    def device_name(handle):
        if handle in devices:
            return devices[handle]

        size = w.UINT(0)

        result = get_info(
            handle, RIDI_DEVICENAME,
            None, c.byref(size)
        )

        if result == 0xFFFFFFFF or size.value == 0:
            return "DESCONOCIDO"

        buffer = c.create_unicode_buffer(size.value + 1)
        size.value = len(buffer)

        result = get_info(
            handle, RIDI_DEVICENAME,
            buffer, c.byref(size)
        )

        if result == 0xFFFFFFFF:
            return "DESCONOCIDO"

        devices[handle] = buffer.value
        return buffer.value

    def process_input(raw_handle):
        size = w.UINT(0)

        result = get_raw(
            raw_handle, RID_INPUT,
            None, c.byref(size),
            c.sizeof(RAWINPUTHEADER)
        )

        if result == 0xFFFFFFFF or size.value < c.sizeof(RAWINPUT):
            return

        buffer = c.create_string_buffer(size.value)

        result = get_raw(
            raw_handle, RID_INPUT,
            buffer, c.byref(size),
            c.sizeof(RAWINPUTHEADER)
        )

        if result == 0xFFFFFFFF or result < c.sizeof(RAWINPUT):
            return

        raw = RAWINPUT.from_buffer_copy(buffer)

        if raw.header.dwType != 0:
            return

        name = device_name(raw.header.hDevice)

        # Ignorar cualquier dispositivo que no sea el PR-03.
        if DEVICE_ID not in name.upper():
            return

        if name not in statistics:
            statistics[name] = {
                "movements": 0,
                "left": 0,
                "right": 0
            }
            print("\nPR-03 identificado:", name, flush=True)

        mouse = raw.mouse

        if mouse.lLastX or mouse.lLastY:
            statistics[name]["movements"] += 1

        flags = mouse.ulButtons & 0xFFFF

        if flags & LEFT_DOWN:
            buttons["left"] = True
            statistics[name]["left"] += 1
            print("Izquierdo: PRESIONADO", flush=True)

        if flags & LEFT_UP:
            buttons["left"] = False
            print("Izquierdo: LIBERADO", flush=True)

        if flags & RIGHT_DOWN:
            buttons["right"] = True
            statistics[name]["right"] += 1
            print("Derecho: PRESIONADO", flush=True)

        if flags & RIGHT_UP:
            buttons["right"] = False
            print("Derecho: LIBERADO", flush=True)

        if buttons["left"] and buttons["right"]:
            if state["both_since"] is None:
                state["both_since"] = time.monotonic()
                state["activated"] = False
                print("Combinacion detectada. Cronometro iniciado.",
                      flush=True)
        else:
            state["both_since"] = None
            state["activated"] = False

    @WNDPROC
    def wndproc(hwnd, msg, wp, lp):
        if msg == WM_INPUT:
            try:
                process_input(lp)
            except Exception as error:
                print("Error de captura:", error, flush=True)

        return defproc(hwnd, msg, wp, lp)

    instance = k.GetModuleHandleW(None)
    class_name = "CodePenModeDetector"

    wc = WNDCLASS()
    wc.lpfnWndProc = wndproc
    wc.hInstance = instance
    wc.lpszClassName = class_name

    if not register_class(c.byref(wc)):
        raise c.WinError(c.get_last_error())

    hwnd = None

    try:
        hwnd = create_window(
            0, class_name, "CodePen",
            0, 0, 0, 0, 0,
            None, None, instance, None
        )

        if not hwnd:
            raise c.WinError(c.get_last_error())

        device = RAWINPUTDEVICE(
            0x01, 0x02, RIDEV_INPUTSINK, hwnd
        )

        if not register_raw(
            c.byref(device), 1, c.sizeof(device)
        ):
            raise c.WinError(c.get_last_error())

        print("\n===== CODEPEN =====")
        print("Modo inicial: NAVEGACION")
        print("Mantener ambos botones durante 2 segundos.")
        print("Duracion maxima: 15 segundos.")
        print("No bloquea ni oculta el cursor.\n", flush=True)

        msg = MSG()
        deadline = time.monotonic() + DURATION

        while time.monotonic() < deadline:

            for _ in range(64):
                if not peek(
                    c.byref(msg), None, 0, 0, PM_REMOVE
                ):
                    break

                translate(c.byref(msg))
                dispatch(c.byref(msg))

            started = state["both_since"]

            if (
                started is not None
                and not state["activated"]
                and time.monotonic() - started >= 2.0
            ):
                state["mode"] = (
                    "ESCRITURA"
                    if state["mode"] == "NAVEGACION"
                    else "NAVEGACION"
                )

                state["activated"] = True

                print(
                    "\n*** MODO CAMBIADO: "
                    + state["mode"] + " ***\n",
                    flush=True
                )

            time.sleep(0.005)

    finally:
        if hwnd:
            destroy(hwnd)

        unregister(class_name, instance)

    print("\n===== RESULTADOS =====")

    for name, data in statistics.items():
        print("\nDispositivo:", name)
        print("Movimientos:", data["movements"])
        print("Pulsaciones izquierdas:", data["left"])
        print("Pulsaciones derechas:", data["right"])

    print("Modo final:", state["mode"])
    print("Prueba terminada.")

    return 0


def supervisor():
    print("Supervisor activo.", flush=True)

    process = subprocess.Popen([
        sys.executable, __file__, "--capture"
    ])

    try:
        return process.wait(timeout=WATCHDOG)

    except subprocess.TimeoutExpired:
        print("Watchdog: finalizando proceso.")
        process.kill()
        process.wait()
        return 1

    except KeyboardInterrupt:
        print("Cancelacion solicitada.")
        process.kill()
        process.wait()
        return 130


if __name__ == "__main__":
    if "--capture" in sys.argv:
        sys.exit(capture())
    else:
        sys.exit(supervisor())
