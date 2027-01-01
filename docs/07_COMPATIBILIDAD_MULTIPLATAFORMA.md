# 07. Compatibilidad multiplataforma

## 1. Objetivo

Ofrecer el mismo comportamiento de escritura manuscrita en Windows y Android, compartiendo el núcleo y aislando las integraciones nativas.

## 2. Código compartido

Se propone compartir:
- Modelos de entrada.
- Normalización de eventos.
- Procesamiento geométrico.
- Segmentación.
- Reconocimiento, si las dependencias lo permiten.
- Gestos personalizados.
- Composición de texto.
- Gestión de candidatos y correcciones.
- Configuración y persistencia portable.

## 3. Código específico de plataforma

Se implementará por separado:
- Captura global o de sistema de los movimientos.
- Ocultación del cursor.
- Supresión o redirección de eventos, si es permitida.
- Integración con el campo de texto activo.
- Permisos y ciclo de vida del servicio.
- Acceso al sistema de archivos.

## 4. Android

### Entrada de texto
Investigar `InputMethodService` y `InputConnection`.

Documentación:
https://developer.android.com/develop/ui/views/touch-and-input/creating-input-method

### Captura de mouse
Investigar `MotionEvent`, `InputDevice`, fuentes de puntero y eventos de botones.

Documentación:
https://developer.android.com/reference/android/view/MotionEvent

### Restricción importante
Un IME puede recibir eventos asociados a su propia interfaz de entrada, pero una aplicación Android ordinaria no puede asumir que capturará globalmente todos los movimientos del mouse mientras otra aplicación está activa.

Se debe probar una arquitectura realista:
- El PR-03 puede interactuar con la superficie del método de entrada.
- El IME puede enviar texto al campo activo.
- La escritura fuera de la superficie del IME y la captura global requieren investigación adicional y no se consideran garantizadas.

## 5. Windows

### Captura
Investigar Raw Input y APIs de puntero según el dispositivo.

Documentación:
https://learn.microsoft.com/en-us/windows/win32/inputdev/raw-input

### Integración de texto
Investigar Text Services Framework (TSF).

Documentación:
https://learn.microsoft.com/en-us/windows/win32/tsf/text-services-framework

### Restricción importante
Raw Input permite recibir información de dispositivos, pero no equivale por sí mismo a bloquear la entrada normal del mouse ni a insertar texto en cualquier aplicación.

Se deberá evaluar:
- Captura global de movimientos.
- Ocultación y restauración del cursor.
- Supresión de clics y arrastres durante escritura.
- Inserción y composición de texto.
- Compatibilidad con terminales y aplicaciones elevadas.
- Permisos y políticas de seguridad de Windows.

## 6. Arquitectura recomendada

Kotlin Multiplatform puede compartir lógica de dominio. Compose Multiplatform es un candidato para la UI propia y configuración.

La integración nativa puede requerir código Kotlin/Java en Android y código nativo o interoperabilidad con APIs Windows en escritorio.

La elección final de framework debe confirmarse mediante un prototipo que pruebe:
1. Captura de eventos.
2. Cambio de modo.
3. Supresión de interacción no deseada.
4. Inserción de texto en una aplicación externa.

## 7. Matriz de validación

| Capacidad | Windows | Android |
|---|---|---|
| Mouse estándar | Por probar | Por probar |
| Captura de movimiento | Por probar | Por probar |
| Captura de botones | Por probar | Por probar |
| Captura mientras otra app tiene foco | Por probar | Por probar |
| Ocultar cursor | Por probar | Por probar |
| Suprimir clic/arrastre | Por probar | Por probar |
| Insertar texto externo | Por probar | Por probar |
| Reconocimiento local | Por implementar | Por implementar |
| Gestos personalizados | Por implementar | Por implementar |

## 8. Estrategia

Comenzar con Windows para validar la captura y el control de eventos. Posteriormente construir la integración Android y comprobar sus límites reales. No declarar compatibilidad multiplataforma hasta completar la matriz.
