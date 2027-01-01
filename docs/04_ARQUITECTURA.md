# 04. Arquitectura propuesta

## 1. Estilo arquitectónico

Se propone una arquitectura modular por capas, con puertos y adaptadores (arquitectura hexagonal).

El principio central es separar:

- Captura de movimientos del dispositivo.
- Normalización y procesamiento de trazos.
- Reconocimiento manuscrito.
- Interpretación de gestos.
- Gestión del texto.
- Integración de entrada de texto con el sistema operativo.

La lógica de negocio deberá compartirse siempre que sea viable. La captura global y la inserción de texto serán específicas de cada plataforma.

## 2. Diagrama lógico

```text
                   PR-03 / Mouse compatible
                             |
                +------------+------------+
                |                         |
          Windows Adapter           Android Adapter
                |                         |
                +------------+------------+
                             |
                    Input Event Model
                             |
                      Stroke Engine
                             |
                    Recognition Engine
                             |
             +---------------+---------------+
             |               |               |
        Word/Character   Gesture Manager   Candidate Manager
        Recognition      Separator/Enter   Corrections
             |               |               |
             +---------------+---------------+
                             |
                       Text Composer
                             |
             +---------------+---------------+
             |                               |
       Windows Text Output              Android IME
       Integration                      InputConnection
             |                               |
             +---------------+---------------+
                             |
                    Active text field
```

## 3. Capas

### 3.1. Adaptadores de entrada

Responsabilidad:

- Recibir movimientos y botones.
- Obtener coordenadas y marcas de tiempo.
- Identificar el tipo de dispositivo cuando esté disponible.
- Convertir eventos nativos al modelo común.
- Gestionar limitaciones del sistema operativo.

No deberán contener lógica de reconocimiento de escritura.

### 3.2. Modelo común de entrada

Modelo conceptual:

```kotlin
enum class InputDeviceType {
    MOUSE,
    STYLUS,
    TOUCH,
    GRAPHICS_TABLET,
    UNKNOWN
}

enum class InputPhase {
    START,
    MOVE,
    END,
    HOVER
}

data class InputSample(
    val x: Float,
    val y: Float,
    val timestamp: Long,
    val deviceType: InputDeviceType,
    val phase: InputPhase,
    val leftButtonPressed: Boolean,
    val rightButtonPressed: Boolean,
    val pressure: Float? = null,
    val tiltX: Float? = null,
    val tiltY: Float? = null
)
```

Las coordenadas deberán definirse en un espacio normalizado apropiado. Los campos de presión e inclinación son opcionales y no se deben inventar.

### 3.3. Stroke Engine

Responsabilidad:

- Reconstruir trayectorias.
- Filtrar ruido.
- Normalizar escalas y posiciones.
- Segmentar trazos.
- Mantener marcas de tiempo y orden.
- Convertir movimientos relativos en una trayectoria utilizable.

El PR-03 es un mouse relativo: no se debe interpretar el desplazamiento como posición absoluta sobre la superficie física.

### 3.4. Recognition Engine

Responsabilidad:

- Reconocer caracteres, números, signos y palabras.
- Entregar candidatos con puntuaciones cuando el motor lo permita.
- Producir resultados provisionales y estabilizados.
- Admitir perfiles general y programación.

La selección de la biblioteca definitiva está pendiente de pruebas comparativas. Lipi Toolkit y el algoritmo $Q son candidatos de investigación, no dependencias aprobadas.

### 3.5. Gesture Manager

Responsabilidad:

- Registrar el gesto separador personalizado.
- Registrar el gesto de Enter (↵).
- Reconocer los gestos durante la escritura.
- Evitar confundirlos con caracteres ordinarios.
- Guardar las plantillas localmente.

### 3.6. Text Composer

Responsabilidad:

- Construir el texto final a partir de resultados de reconocimiento y gestos.
- Mantener el texto provisional y estabilizado.
- Aplicar espacios y saltos de línea.
- Proteger correcciones manuales.
- Gestionar deshacer y rehacer dentro de las capacidades disponibles.

### 3.7. Integración de texto

Android:
- Investigar `InputMethodService`.
- Utilizar `InputConnection` para componer y confirmar texto.
- Verificar el comportamiento en campos de texto reales.

Windows:
- Evaluar Text Services Framework (TSF) para una integración de entrada más completa.
- Evaluar alternativas de inserción de texto para el MVP.
- No asumir que Raw Input por sí solo puede bloquear eventos o insertar texto.
- Probar terminales y aplicaciones con controles personalizados.

## 4. Tecnología propuesta

| Área | Candidato |
|---|---|
| Lenguaje compartido | Kotlin |
| UI multiplataforma | Compose Multiplatform |
| Integración Android | APIs Android nativas |
| Integración Windows | APIs nativas Windows |
| Captura Windows | Raw Input y/o mecanismos complementarios, según prueba |
| Entrada Android | InputMethodService |
| Entrada Windows | Evaluar TSF y alternativa MVP |
| Reconocimiento geométrico | Evaluar implementación de $Q |
| Reconocimiento alfanumérico | Evaluar Lipi Toolkit y alternativas |
| Persistencia | Almacenamiento local sencillo |

La elección de Kotlin Multiplatform y Compose Multiplatform es provisional hasta comprobar la viabilidad de integrar las APIs nativas necesarias.

## 5. Estructura de repositorio propuesta

```text
CodePen/
├── README.md
├── docs/
├── composeApp/
│   └── src/
│       ├── commonMain/
│       ├── androidMain/
│       └── desktopMain/
├── shared/
│   └── src/
│       ├── commonMain/
│       │   ├── input/
│       │   ├── strokes/
│       │   ├── recognition/
│       │   ├── gestures/
│       │   ├── text/
│       │   └── configuration/
│       └── commonTest/
├── platform/
│   ├── android/
│   └── windows/
├── recognition/
│   ├── adapters/
│   └── benchmarks/
└── tests/
    ├── input/
    ├── recognition/
    └── integration/
```

La estructura final deberá adaptarse al sistema de compilación seleccionado. No es necesario crear todos los directorios antes de validar la prueba de concepto.

## 6. Decisiones arquitectónicas

- ADR-001: compartir lógica de dominio y reconocimiento; aislar APIs de plataforma.
- ADR-002: el PR-03 se tratará inicialmente como mouse, no como lápiz activo.
- ADR-003: el texto se enviará al campo de destino, no a un editor obligatorio de CodePen.
- ADR-004: la superficie de dibujo no será una ventana flotante obligatoria. El movimiento físico del PR-03 puede ocurrir fuera de la pantalla.
- ADR-005: el cursor puede ocultarse visualmente durante escritura, pero la captura interna debe continuar.
- ADR-006: la viabilidad de captura global y supresión de eventos debe demostrarse por plataforma antes de fijar la implementación.
