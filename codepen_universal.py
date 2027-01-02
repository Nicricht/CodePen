
import ctypes as ct
from ctypes import wintypes as wt
import time
import sys

# =====================================================
# CODEPEN UNIVERSAL
# Alternancia de modos + bloqueo real de clics
# =====================================================

DEVICE_ID = "VID_3151&PID_3020"

HOLD_SECONDS = 2.0
POLL_INTERVAL = 0.005

# Windows messages
WM_INPUT = 0x00FF
WM_HOTKEY = 0x0312

# Raw Input
RID_INPUT = 0x10000003
RIDI_DEVICENAME = 0x20000007
RIDEV_INPUTSINK = 0x100
PM_REMOVE = 0x0001

# PR-03 button flags
LEFT_DOWN = 0x0001
LEFT_UP = 0x0002
RIGHT_DOWN = 0x0004
RIGHT_UP = 0x0008

# Low-level mouse hook
WH_MOUSE_LL = 14
HC_ACTION = 0

WM_LBUTTONDOWN = 0x0201
WM_RBUTTONDOWN = 0x0204

# Emergency hotkey
HOTKEY_ID = 1
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000
VK_F11 = 0x7A


def main():

    user32 = ct.WinDLL("user32", use_last_error=True)
    kernel32 = ct.WinDLL("kernel32", use_last_error=True)

    LRESULT = ct.c_ssize_t

    # =================================================
    # STRUCTURES
    # =================================================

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

    # =================================================
    # WINDOWS API
    # =================================================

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
        [
            ct.POINTER(MSG), wt.HWND,
            wt.UINT, wt.UINT, wt.UINT
        ],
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

    set_hook = api(
        "SetWindowsHookExW",
        [ct.c_int, ct.c_void_p, wt.HINSTANCE, wt.DWORD],
        wt.HANDLE
    )

    call_next_hook = api(
        "CallNextHookEx",
        [wt.HANDLE, ct.c_int, wt.WPARAM, wt.LPARAM],
        LRESULT
    )

    unhook = api(
        "UnhookWindowsHookEx",
        [wt.HANDLE],
        wt.BOOL
    )

    kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
    kernel32.GetModuleHandleW.restype = wt.HINSTANCE

    # =================================================
    # ESTADO
    # =================================================

    devices = {}

    buttons = {
        "left": False,
        "right": False
    }

    mode = "NAVEGACION"
    both_since = None
    toggle_armed = True

    running = True
    errors = []

    hook_handle = None
    hwnd = None
    registered = False
    hotkey_registered = False

    # =================================================
    # INFORMACION DE MODO
    # =================================================

    def show_mode():

        print("\n" + "=" * 46)
        print("          CODEPEN UNIVERSAL")
        print("=" * 46)
        print("MODO:", mode)

        if mode == "NAVEGACION":
            print("Clics: PERMITIDOS")
            print("Cursor: PERMITIDO")
            print("Mantén ambos botones 2 segundos para escribir.")

        else:
            print("Clic izquierdo: BLOQUEADO")
            print("Clic derecho: BLOQUEADO")
            print("Cursor: PERMITIDO")
            print("Teclado: PERMITIDO")
            print("Reconocimiento: pendiente de integración.")

        print("----------------------------------------------")
        print("Emergencia: CTRL + SHIFT + F11")
        print("=" * 46, flush=True)

    # =================================================
    # IDENTIFICAR DISPOSITIVO
    # =================================================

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

    # =================================================
    # PROCESAR RAW INPUT
    # =================================================

    def process_input(raw_handle):

        nonlocal both_since, toggle_armed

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

        flags = raw.mouse.ulButtons & 0xFFFF

        if flags & LEFT_DOWN:
            buttons["left"] = True

        if flags & LEFT_UP:
            buttons["left"] = False

        if flags & RIGHT_DOWN:
            buttons["right"] = True

        if flags & RIGHT_UP:
            buttons["right"] = False

        both_pressed = (
            buttons["left"] and buttons["right"]
        )

        neither_pressed = (
            not buttons["left"] and not buttons["right"]
        )

        if both_pressed:

            if both_since is None and toggle_armed:

                both_since = time.monotonic()

                print(
                    "\nAmbos botones detectados. "
                    "Midiendo 2 segundos...",
                    flush=True
                )

        else:

            both_since = None

            if neither_pressed and not toggle_armed:

                toggle_armed = True

                print(
                    "Botones liberados. "
                    "Nueva activacion disponible.",
                    flush=True
                )

    # =================================================
    # HOOK GLOBAL DE CLICS
    # =================================================

    HOOKPROC = ct.WINFUNCTYPE(
        LRESULT,
        ct.c_int,
        wt.WPARAM,
        wt.LPARAM
    )

    @HOOKPROC
    def mouse_hook(n_code, w_param, l_param):

        if n_code >= HC_ACTION and mode == "ESCRITURA":

            # Bloquear nuevas pulsaciones de ambos botones.
            # Las liberaciones se permiten para evitar
            # dejar un botón físicamente atascado.

            if w_param in (
                WM_LBUTTONDOWN,
                WM_RBUTTONDOWN
            ):
                return 1

        return call_next_hook(
            hook_handle,
            n_code,
            w_param,
            l_param
        )

    # =================================================
    # VENTANA WINDOWS
    # =================================================

    @ct.WINFUNCTYPE(
        LRESULT,
        wt.HWND,
        wt.UINT,
        wt.WPARAM,
        wt.LPARAM
    )
    def wndproc(hwnd_window, msg, wp, lp):

        nonlocal running

        if msg == WM_INPUT:

            try:
                process_input(lp)

            except Exception as error:
                errors.append(str(error))

        elif msg == WM_HOTKEY and wp == HOTKEY_ID:

            print("\n*** SALIDA DE EMERGENCIA ***")
            print("Desactivando CodePen Universal.")
            running = False

        return defproc(hwnd_window, msg, wp, lp)

    # =================================================
    # INICIALIZACION
    # =================================================

    instance = kernel32.GetModuleHandleW(None)
    class_name = "CodePenUniversalWindow"

    wc = WNDCLASS()
    wc.lpfnWndProc = ct.cast(wndproc, ct.c_void_p).value
    wc.hInstance = instance
    wc.lpszClassName = class_name

    try:

        if not register_class(ct.byref(wc)):
            raise ct.WinError(ct.get_last_error())

        registered = True

        hwnd = create_window(
            0,
            class_name,
            "CodePen Universal",
            0,
            0, 0, 0, 0,
            None, None, instance, None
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

        # Instalar hook global.
        hook_handle = set_hook(
            WH_MOUSE_LL,
            ct.cast(mouse_hook, ct.c_void_p),
            instance,
            0
        )

        if not hook_handle:
            raise ct.WinError(ct.get_last_error())

        print("\n===== CODEPEN UNIVERSAL =====")
        print("Dispositivo:", DEVICE_ID)
        print("Alternancia: ambos botones durante 2 segundos")
        print("Bloqueo real de clics: PREPARADO")
        print("Salida de emergencia: CTRL + SHIFT + F11")

        show_mode()

        message = MSG()

        # =================================================
        # BUCLE PRINCIPAL
        # =================================================

        while running:

            for _ in range(64):

                if not peek(
                    ct.byref(message),
                    None,
                    0,
                    0,
                    PM_REMOVE
                ):
                    break

                translate(ct.byref(message))
                dispatch(ct.byref(message))

            if errors:
                raise RuntimeError(errors[0])

            if (
                both_since is not None
                and toggle_armed
                and time.monotonic() - both_since >= HOLD_SECONDS
            ):

                mode = (
                    "ESCRITURA"
                    if mode == "NAVEGACION"
                    else "NAVEGACION"
                )

                # Exigir que ambos botones se liberen
                # antes de permitir otra activación.

                toggle_armed = False
                both_since = None

                print("\n*** CAMBIO DE MODO CONFIRMADO ***")

                show_mode()

            time.sleep(POLL_INTERVAL)

    finally:

        # Primero retirar el hook para recuperar
        # inmediatamente el control del mouse.

        if hook_handle:
            unhook(hook_handle)
            hook_handle = None

        if hotkey_registered and hwnd:
            unregister_hotkey(hwnd, HOTKEY_ID)

        if hwnd:
            destroy(hwnd)

        if registered:
            unregister(class_name, instance)

        print("\nCodePen Universal finalizado.")
        print("El hook de bloqueo fue retirado.")


if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:
        print("\nCancelado por el usuario.")

    except Exception as error:
        print("\nERROR:", type(error).__name__, error)
        sys.exit(1)
