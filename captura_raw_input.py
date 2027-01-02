
import ctypes as c
from ctypes import wintypes as w
import subprocess
import sys
import time


DURACION = 10
VID_PID = "VID_3151&PID_3020"


def capturar():

    u = c.WinDLL("user32", use_last_error=True)
    k = c.WinDLL("kernel32", use_last_error=True)

    WM_INPUT = 0x00FF
    RID_INPUT = 0x10000003
    RIDI_DEVICENAME = 0x20000007
    RIDEV_INPUTSINK = 0x00000100
    PM_REMOVE = 0x0001

    LRESULT = c.c_ssize_t

    WNDPROC = c.WINFUNCTYPE(
        LRESULT,
        w.HWND,
        w.UINT,
        w.WPARAM,
        w.LPARAM
    )

    class WNDCLASS(c.Structure):
        _fields_ = [
            ("style", w.UINT),
            ("lpfnWndProc", WNDPROC),
            ("cbClsExtra", c.c_int),
            ("cbWndExtra", c.c_int),
            ("hInstance", w.HINSTANCE),
            ("hIcon", w.HICON),
            ("hCursor", w.HANDLE),
            ("hbrBackground", w.HBRUSH),
            ("lpszMenuName", w.LPCWSTR),
            ("lpszClassName", w.LPCWSTR)
        ]

    class RAWINPUTDEVICE(c.Structure):
        _fields_ = [
            ("usUsagePage", w.USHORT),
            ("usUsage", w.USHORT),
            ("dwFlags", w.DWORD),
            ("hwndTarget", w.HWND)
        ]

    class RAWINPUTHEADER(c.Structure):
        _fields_ = [
            ("dwType", w.DWORD),
            ("dwSize", w.DWORD),
            ("hDevice", w.HANDLE),
            ("wParam", w.WPARAM)
        ]

    class RAWMOUSE(c.Structure):
        _fields_ = [
            ("usFlags", w.USHORT),
            ("ulButtons", w.ULONG),
            ("ulRawButtons", w.ULONG),
            ("lLastX", w.LONG),
            ("lLastY", w.LONG),
            ("ulExtraInformation", w.ULONG)
        ]

    class RAWINPUT(c.Structure):
        _fields_ = [
            ("header", RAWINPUTHEADER),
            ("mouse", RAWMOUSE)
        ]

    class MSG(c.Structure):
        _fields_ = [
            ("hwnd", w.HWND),
            ("message", w.UINT),
            ("wParam", w.WPARAM),
            ("lParam", w.LPARAM),
            ("time", w.DWORD),
            ("pt", w.POINT),
            ("lPrivate", w.DWORD)
        ]

    # Declaraciones compatibles con Windows de 64 bits.

    def configurar(nombre, argumentos, retorno):
        funcion = getattr(u, nombre)
        funcion.argtypes = argumentos
        funcion.restype = retorno

    configurar(
        "DefWindowProcW",
        [w.HWND, w.UINT, w.WPARAM, w.LPARAM],
        LRESULT
    )

    configurar(
        "RegisterClassW",
        [c.POINTER(WNDCLASS)],
        w.ATOM
    )

    configurar(
        "CreateWindowExW",
        [
            w.DWORD,
            w.LPCWSTR,
            w.LPCWSTR,
            w.DWORD,
            c.c_int,
            c.c_int,
            c.c_int,
            c.c_int,
            w.HWND,
            w.HMENU,
            w.HINSTANCE,
            c.c_void_p
        ],
        w.HWND
    )

    configurar(
        "RegisterRawInputDevices",
        [
            c.POINTER(RAWINPUTDEVICE),
            w.UINT,
            w.UINT
        ],
        w.BOOL
    )

    configurar(
        "GetRawInputData",
        [
            w.HANDLE,
            w.UINT,
            c.c_void_p,
            c.POINTER(w.UINT),
            w.UINT
        ],
        w.UINT
    )

    configurar(
        "GetRawInputDeviceInfoW",
        [
            w.HANDLE,
            w.UINT,
            c.c_void_p,
            c.POINTER(w.UINT)
        ],
        w.UINT
    )

    configurar(
        "PeekMessageW",
        [
            c.POINTER(MSG),
            w.HWND,
            w.UINT,
            w.UINT,
            w.UINT
        ],
        w.BOOL
    )

    configurar(
        "DispatchMessageW",
        [c.POINTER(MSG)],
        LRESULT
    )

    configurar(
        "TranslateMessage",
        [c.POINTER(MSG)],
        w.BOOL
    )

    configurar(
        "DestroyWindow",
        [w.HWND],
        w.BOOL
    )

    configurar(
        "UnregisterClassW",
        [w.LPCWSTR, w.HINSTANCE],
        w.BOOL
    )

    k.GetModuleHandleW.argtypes = [w.LPCWSTR]
    k.GetModuleHandleW.restype = w.HMODULE

    ERROR_UINT = 0xFFFFFFFF

    dispositivos = {}
    resultados = {}
    errores = []

    def obtener_nombre(handle):

        if handle in dispositivos:
            return dispositivos[handle]

        longitud = w.UINT(0)

        respuesta = u.GetRawInputDeviceInfoW(
            handle,
            RIDI_DEVICENAME,
            None,
            c.byref(longitud)
        )

        if respuesta == ERROR_UINT or not longitud.value:
            return "DESCONOCIDO"

        buffer = c.create_unicode_buffer(
            longitud.value + 1
        )

        longitud.value = len(buffer)

        respuesta = u.GetRawInputDeviceInfoW(
            handle,
            RIDI_DEVICENAME,
            buffer,
            c.byref(longitud)
        )

        if respuesta == ERROR_UINT:
            return "DESCONOCIDO"

        nombre = buffer.value

        dispositivos[handle] = nombre

        return nombre

    def procesar(lp):

        tamano = w.UINT(0)

        respuesta = u.GetRawInputData(
            lp,
            RID_INPUT,
            None,
            c.byref(tamano),
            c.sizeof(RAWINPUTHEADER)
        )

        if respuesta == ERROR_UINT:
            return

        if tamano.value < c.sizeof(RAWINPUT):
            return

        buffer = c.create_string_buffer(tamano.value)

        respuesta = u.GetRawInputData(
            lp,
            RID_INPUT,
            buffer,
            c.byref(tamano),
            c.sizeof(RAWINPUTHEADER)
        )

        if respuesta == ERROR_UINT:
            return

        if respuesta < c.sizeof(RAWINPUT):
            return

        raw = RAWINPUT.from_buffer_copy(buffer)

        if raw.header.dwType != 0:
            return

        handle = raw.header.hDevice

        nombre = obtener_nombre(handle)

        if handle not in resultados:

            resultados[handle] = {
                "nombre": nombre,
                "pr03": VID_PID in nombre.upper(),
                "movimientos": 0,
                "dx": 0,
                "dy": 0,
                "izquierdo": 0,
                "derecho": 0
            }

        datos = resultados[handle]

        dx = raw.mouse.lLastX
        dy = raw.mouse.lLastY

        if dx != 0 or dy != 0:

            datos["movimientos"] += 1
            datos["dx"] += dx
            datos["dy"] += dy

        botones = raw.mouse.ulButtons & 0xFFFF

        if botones & 0x0001:
            datos["izquierdo"] += 1

        if botones & 0x0004:
            datos["derecho"] += 1

    @WNDPROC
    def procedimiento(hwnd, msg, wp, lp):

        if msg == WM_INPUT:

            try:
                procesar(lp)

            except Exception as error:

                if not errores:
                    errores.append(str(error))

        return u.DefWindowProcW(
            hwnd, msg, wp, lp
        )

    instancia = k.GetModuleHandleW(None)

    clase = WNDCLASS()
    clase.lpfnWndProc = procedimiento
    clase.hInstance = instancia
    clase.lpszClassName = "CodePenCapturaPasiva"

    if not u.RegisterClassW(c.byref(clase)):
        raise c.WinError(c.get_last_error())

    hwnd = None

    try:

        hwnd = u.CreateWindowExW(
            0,
            clase.lpszClassName,
            "CodePen",
            0,
            0, 0, 0, 0,
            None,
            None,
            instancia,
            None
        )

        if not hwnd:
            raise c.WinError(c.get_last_error())

        dispositivo = RAWINPUTDEVICE(
            0x01,
            0x02,
            RIDEV_INPUTSINK,
            hwnd
        )

        if not u.RegisterRawInputDevices(
            c.byref(dispositivo),
            1,
            c.sizeof(RAWINPUTDEVICE)
        ):
            raise c.WinError(c.get_last_error())

        print("\n========== CODEPEN ==========")
        print("Captura PASIVA iniciada.")
        print("Duracion: 10 segundos.")
        print("Mueve el PR-03.")
        print("Puedes cancelar con Ctrl+C.\n", flush=True)

        mensaje = MSG()

        limite = time.monotonic() + DURACION

        while time.monotonic() < limite:

            # Procesamiento limitado por iteracion.

            for _ in range(64):

                if time.monotonic() >= limite:
                    break

                if not u.PeekMessageW(
                    c.byref(mensaje),
                    None,
                    0,
                    0,
                    PM_REMOVE
                ):
                    break

                u.TranslateMessage(c.byref(mensaje))
                u.DispatchMessageW(c.byref(mensaje))

            if errores:
                break

            time.sleep(0.005)

    finally:

        if hwnd:
            u.DestroyWindow(hwnd)

        u.UnregisterClassW(
            clase.lpszClassName,
            instancia
        )

    print("\n========== RESULTADOS ==========")

    if not resultados:
        print("No se detectaron eventos.")

    for handle, datos in resultados.items():

        print("\nDispositivo:", handle)

        if datos["pr03"]:
            print("Identificacion: PR-03")
        else:
            print("Identificacion: Otro dispositivo")

        print("Ruta:", datos["nombre"])
        print("Movimientos:", datos["movimientos"])
        print("Desplazamiento X:", datos["dx"])
        print("Desplazamiento Y:", datos["dy"])
        print("Clics izquierdos:", datos["izquierdo"])
        print("Clics derechos:", datos["derecho"])

    if errores:
        print("\nError de captura:", errores[0])
        return 1

    print("\nCaptura finalizada correctamente.")

    return 0


def supervisor():

    print("Supervisor de seguridad activado.", flush=True)

    proceso = subprocess.Popen([
        sys.executable,
        __file__,
        "--capturar"
    ])

    try:

        return proceso.wait(timeout=DURACION + 3)

    except subprocess.TimeoutExpired:

        print("\nTiempo maximo alcanzado.")
        return 1

    except KeyboardInterrupt:

        print("\nCancelacion solicitada.")
        return 130

    finally:

        if proceso.poll() is None:

            proceso.kill()
            proceso.wait()

            print("Capturador terminado.")

        print("Supervisor finalizado.")


if __name__ == "__main__":

    if "--capturar" in sys.argv:
        sys.exit(capturar())
    else:
        sys.exit(supervisor())
