
import ctypes as ct
from ctypes import wintypes as wt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

# Configuracion
DURATION = 12
WATCHDOG = 16
DEVICE_ID = "VID_3151&PID_3020"

WM_INPUT = 0x00FF
RID_INPUT = 0x10000003
RIDI_DEVICENAME = 0x20000007
RIDEV_INPUTSINK = 0x100
PM_REMOVE = 0x0001

LEFT_DOWN = 0x0001
LEFT_UP = 0x0002

RIGHT_DOWN = 0x0004
RIGHT_UP = 0x0008
MOVE_ABSOLUTE = 0x0001

OUTPUT = Path(__file__).resolve().parent / "trazos_dual.json"


def capture():

    u = ct.WinDLL("user32", use_last_error=True)
    k = ct.WinDLL("kernel32", use_last_error=True)

    LRESULT = ct.c_ssize_t

    WNDPROC = ct.WINFUNCTYPE(
        LRESULT, wt.HWND, wt.UINT,
        wt.WPARAM, wt.LPARAM
    )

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
            ("lpszClassName", wt.LPCWSTR)
        ]

    class RAWINPUTDEVICE(ct.Structure):
        _fields_ = [
            ("usUsagePage", wt.USHORT),
            ("usUsage", wt.USHORT),
            ("dwFlags", wt.DWORD),
            ("hwndTarget", wt.HWND)
        ]

    class RAWINPUTHEADER(ct.Structure):
        _fields_ = [
            ("dwType", wt.DWORD),
            ("dwSize", wt.DWORD),
            ("hDevice", wt.HANDLE),
            ("wParam", wt.WPARAM)
        ]

    class RAWMOUSE(ct.Structure):
        _fields_ = [
            ("usFlags", wt.USHORT),
            ("ulButtons", wt.ULONG),
            ("ulRawButtons", wt.ULONG),
            ("lLastX", wt.LONG),
            ("lLastY", wt.LONG),
            ("ulExtraInformation", wt.ULONG)
        ]

    class RAWINPUT(ct.Structure):
        _fields_ = [
            ("header", RAWINPUTHEADER),
            ("mouse", RAWMOUSE)
        ]

    class MSG(ct.Structure):
        _fields_ = [
            ("hwnd", wt.HWND),
            ("message", wt.UINT),
            ("wParam", wt.WPARAM),
            ("lParam", wt.LPARAM),
            ("time", wt.DWORD),
            ("pt", wt.POINT),
            ("lPrivate", wt.DWORD)
        ]

    def api(name, args, result):
        fn = getattr(u, name)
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
        [ct.POINTER(MSG), wt.HWND,
         wt.UINT, wt.UINT, wt.UINT],
        wt.BOOL
    )

    translate = api(
        "TranslateMessage", [ct.POINTER(MSG)], wt.BOOL
    )

    dispatch = api(
        "DispatchMessageW", [ct.POINTER(MSG)], LRESULT
    )

    destroy = api(
        "DestroyWindow", [wt.HWND], wt.BOOL
    )

    unregister = api(
        "UnregisterClassW",
        [wt.LPCWSTR, wt.HINSTANCE], wt.BOOL
    )

    k.GetModuleHandleW.argtypes = [wt.LPCWSTR]
    k.GetModuleHandleW.restype = wt.HINSTANCE

    # Estado global de la captura
    devices = {}
    strokes = []
    active_stroke = None

    position = {"x": 0, "y": 0}
    absolute_events = 0
    errors = []

    def device_name(handle):

        if handle in devices:
            return devices[handle]

        size = wt.UINT(0)

        result = get_info(
            handle, RIDI_DEVICENAME,
            None, ct.byref(size)
        )

        if result == 0xFFFFFFFF or not size.value:
            return ""

        buffer = ct.create_unicode_buffer(size.value + 1)
        size.value = len(buffer)

        result = get_info(
            handle, RIDI_DEVICENAME,
            buffer, ct.byref(size)
        )

        if result == 0xFFFFFFFF:
            return ""

        devices[handle] = buffer.value
        return buffer.value

    def add_point():

        if active_stroke is None:
            return

        elapsed = (
            time.perf_counter() - active_stroke["_start"]
        ) * 1000

        point = {
            "t_ms": round(elapsed, 3),
            "x": position["x"],
            "y": position["y"]
        }

        active_stroke["points"].append(point)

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

    def process_input(raw_handle):

        nonlocal active_stroke, absolute_events

        size = wt.UINT(0)

        result = get_raw(
            raw_handle, RID_INPUT, None,
            ct.byref(size), ct.sizeof(RAWINPUTHEADER)
        )

        if result == 0xFFFFFFFF or size.value < ct.sizeof(RAWINPUT):
            return

        buffer = ct.create_string_buffer(size.value)

        result = get_raw(
            raw_handle, RID_INPUT, buffer,
            ct.byref(size), ct.sizeof(RAWINPUTHEADER)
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

        # Solo se admiten movimientos relativos.
        if mouse.usFlags & MOVE_ABSOLUTE:
            absolute_events += 1
            return

        dx = mouse.lLastX
        dy = mouse.lLastY

        # Actualizar siempre la posicion global.
        position["x"] += dx
        position["y"] += dy


        # Inicio de escritura o gesto.
        if active_stroke is None:

            if flags & LEFT_DOWN:
                input_type = "texto"

            elif flags & RIGHT_DOWN:
                input_type = "gesto"

            else:
                input_type = None

            if input_type is not None:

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

        # Registrar movimientos mientras se dibuja.
        elif active_stroke is not None and (dx or dy):

            add_point()

        # Finalizar según el botón que inició el trazo.
        if active_stroke is not None:

            input_type = active_stroke["input_type"]

            if (
                input_type == "texto"
                and flags & LEFT_UP
            ):
                add_point()
                finish_stroke("left_release")

            elif (
                input_type == "gesto"
                and flags & RIGHT_UP
            ):
                add_point()
                finish_stroke("right_release")


    @WNDPROC
    def wndproc(hwnd, msg, wp, lp):

        if msg == WM_INPUT:
            try:
                process_input(lp)
            except Exception as error:
                errors.append(str(error))

        return defproc(hwnd, msg, wp, lp)

    instance = k.GetModuleHandleW(None)
    class_name = "CodePenGlobalStroke"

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
            0, class_name, "CodePen",
            0, 0, 0, 0, 0,
            None, None, instance, None
        )

        if not hwnd:
            raise ct.WinError(ct.get_last_error())

        device = RAWINPUTDEVICE(
            0x01, 0x02, RIDEV_INPUTSINK, hwnd
        )

        if not register_raw(
            ct.byref(device), 1,
            ct.sizeof(RAWINPUTDEVICE)
        ):
            raise ct.WinError(ct.get_last_error())

        print("\n===== CODEPEN GLOBAL STROKE =====")
        print("Captura del PR-03.")
        print("Duracion maxima:", DURATION, "segundos.")
        print("Presiona el boton izquierdo para dibujar.")
        print("Suelta para finalizar cada trazo.\n", flush=True)

        deadline = time.monotonic() + DURATION
        msg = MSG()

        while time.monotonic() < deadline:

            for _ in range(64):

                if not peek(
                    ct.byref(msg), None,
                    0, 0, PM_REMOVE
                ):
                    break

                translate(ct.byref(msg))
                dispatch(ct.byref(msg))

            if errors:
                raise RuntimeError(errors[0])

            time.sleep(0.005)

    finally:

        finish_stroke("capture_timeout")

        if hwnd:
            destroy(hwnd)

        if registered:
            unregister(class_name, instance)

        document = {
            "project": "CodePen",
            "device": DEVICE_ID,
            "coordinate_system": "global_relative_mouse_counts",
            "duration_seconds": DURATION,
            "final_position": position,
            "absolute_events_ignored": absolute_events,
            "stroke_count": len(strokes),
            "strokes": strokes
        }

        temporary = OUTPUT.with_suffix(".json.tmp")

        temporary.write_text(
            json.dumps(document, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

        os.replace(temporary, OUTPUT)

        print("\nTrazos registrados:", len(strokes))
        print("Posicion final:", position)
        print("Archivo:", OUTPUT)
        print("Captura finalizada.", flush=True)


def supervisor():

    print("Supervisor activo.", flush=True)

    process = subprocess.Popen([
        sys.executable, __file__, "--capture"
    ])

    try:
        return process.wait(timeout=WATCHDOG)

    except subprocess.TimeoutExpired:
        print("Tiempo maximo alcanzado.")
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
        capture()
    else:
        sys.exit(supervisor())
