
import ctypes as ct
from ctypes import wintypes as wt
import time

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

HOLD_SECONDS = 2.0
TEST_SECONDS = 60.0


def main():
    user32 = ct.WinDLL("user32", use_last_error=True)
    kernel32 = ct.WinDLL("kernel32", use_last_error=True)

    LRESULT = ct.c_ssize_t

    class WNDCLASS(ct.Structure):
        _fields_ = [
            ("style", wt.UINT),
            ("lpfnWndProc", ct.c_void_p),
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

    def api(name, args, result):
        fn = getattr(user32, name)
        fn.argtypes = args
        fn.restype = result
        return fn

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

    defproc = api(
        "DefWindowProcW",
        [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM],
        LRESULT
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

    kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
    kernel32.GetModuleHandleW.restype = wt.HINSTANCE

    devices = {}
    buttons = {"left": False, "right": False}

    both_since = None
    activation_reported = False
    errors = []

    def device_name(handle):
        if handle in devices:
            return devices[handle]

        size = wt.UINT(0)

        result = get_info(
            handle, RIDI_DEVICENAME, None, ct.byref(size)
        )

        if result == 0xFFFFFFFF or size.value == 0:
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

    def process_input(raw_handle):
        nonlocal both_since, activation_reported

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

        flags = raw.mouse.ulButtons & 0xFFFF

        if not flags:
            return

        print(
            f"PR-03 | flags=0x{flags:04X} | "
            f"Izquierdo={buttons['left']} | "
            f"Derecho={buttons['right']}",
            flush=True
        )

        if flags & LEFT_DOWN:
            buttons["left"] = True

        if flags & LEFT_UP:
            buttons["left"] = False

        if flags & RIGHT_DOWN:
            buttons["right"] = True

        if flags & RIGHT_UP:
            buttons["right"] = False

        both_pressed = buttons["left"] and buttons["right"]

        if both_pressed and both_since is None:
            both_since = time.monotonic()
            activation_reported = False
            print("Ambos botones detectados. Midiendo 2 segundos...")

        elif not both_pressed and both_since is not None:
            both_since = None
            activation_reported = False
            print("Combinacion interrumpida o liberada.")

    @ct.WINFUNCTYPE(
        LRESULT, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM
    )
    def wndproc(hwnd, msg, wp, lp):
        if msg == WM_INPUT:
            try:
                process_input(lp)
            except Exception as error:
                errors.append(str(error))

        return defproc(hwnd, msg, wp, lp)

    instance = kernel32.GetModuleHandleW(None)
    class_name = "CodePenButtonDiagnostic"

    wc = WNDCLASS()
    wc.lpfnWndProc = ct.cast(wndproc, ct.c_void_p).value
    wc.hInstance = instance
    wc.lpszClassName = class_name

    registered = False
    hwnd = None

    try:
        if not register_class(ct.byref(wc)):
            raise ct.WinError(ct.get_last_error())

        registered = True

        hwnd = create_window(
            0, class_name, "CodePen Diagnostic",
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

        print("\n===== CODEPEN BUTTON DIAGNOSTIC =====")
        print("Dispositivo:", DEVICE_ID)
        print("Mantén ambos botones durante 2 segundos.")
        print("Esta prueba NO bloquea el mouse.")
        print("Duración máxima:", int(TEST_SECONDS), "segundos.")
        print("Ctrl+C para cancelar.\n")

        start = time.monotonic()
        message = MSG()

        while time.monotonic() - start < TEST_SECONDS:
            for _ in range(64):
                if not peek(
                    ct.byref(message), None,
                    0, 0, PM_REMOVE
                ):
                    break

                translate(ct.byref(message))
                dispatch(ct.byref(message))

            if errors:
                raise RuntimeError(errors[0])

            if (
                both_since is not None
                and not activation_reported
                and time.monotonic() - both_since >= HOLD_SECONDS
            ):
                activation_reported = True
                print("\n*** ACTIVACION DE 2 SEGUNDOS CONFIRMADA ***")
                print("Ambos botones permanecieron presionados.")
                print("Suelta ambos botones para repetir la prueba.\n")

            time.sleep(0.005)

        print("\nPrueba finalizada.")

    finally:
        if hwnd:
            destroy(hwnd)

        if registered:
            unregister(class_name, instance)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nPrueba cancelada por el usuario.")
    except Exception as error:
        print("\nERROR:", type(error).__name__, error)
