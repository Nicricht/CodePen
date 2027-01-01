# 02. Requisitos funcionales

## 1. Convenciones

- **RF:** requisito funcional.
- **Estado propuesto:** función definida en el diseño, todavía no implementada.
- **Pendiente de validación:** requiere una prueba técnica o decisión adicional.

Los requisitos se agrupan por módulos. Los identificadores son estables para facilitar su seguimiento.

## 2. Dispositivo y captura

| ID | Requisito |
|---|---|
| RF-001 | El sistema deberá recibir eventos de movimiento del dispositivo apuntador compatible. |
| RF-002 | El sistema deberá registrar coordenadas X/Y del puntero en el espacio de coordenadas disponible. |
| RF-003 | El sistema deberá registrar marcas de tiempo para ordenar las muestras. |
| RF-004 | El sistema deberá detectar el estado de los botones izquierdo y derecho. |
| RF-005 | El sistema deberá detectar el inicio, movimiento y finalización de un trazo a partir de los eventos disponibles. |
| RF-006 | El sistema deberá normalizar los eventos de entrada a un modelo común, independiente de la plataforma. |
| RF-007 | El sistema deberá tolerar la ausencia de presión, inclinación u otros datos opcionales. |
| RF-008 | El sistema deberá reconstruir trayectorias a partir de movimientos relativos del mouse. |

## 3. Modos de interacción PR-03

| ID | Requisito |
|---|---|
| RF-009 | El sistema deberá disponer de modo navegación y modo escritura. |
| RF-010 | En modo navegación, el PR-03 deberá conservar su comportamiento normal de mouse. |
| RF-011 | En modo escritura, los movimientos capturados deberán utilizarse para reconstruir trazos manuscritos. |
| RF-012 | El sistema deberá alternar entre modos cuando los botones izquierdo y derecho permanezcan presionados simultáneamente durante 2.000 ms. |
| RF-013 | Si cualquiera de los dos botones se libera antes de 2.000 ms, la combinación deberá cancelarse. |
| RF-014 | La combinación de cambio de modo deberá ejecutarse una sola vez por pulsación conjunta. |
| RF-015 | Durante el modo escritura, el cursor deberá ocultarse visualmente cuando la plataforma lo permita. |
| RF-016 | Ocultar el cursor no deberá detener la captura interna de movimientos. |
| RF-017 | Al volver a navegación, el cursor deberá recuperar su representación y comportamiento normal. |
| RF-018 | El sistema deberá evitar que la activación o desactivación produzca trazos accidentales. |
| RF-019 | El sistema deberá finalizar o cancelar de forma segura cualquier trazo pendiente al cambiar de modo. |
| RF-020 | El sistema deberá impedir, en la medida permitida por la plataforma, que los eventos de escritura provoquen clics, selecciones o arrastres involuntarios en la aplicación de destino. |

## 4. Reconocimiento manuscrito

| ID | Requisito |
|---|---|
| RF-021 | El sistema deberá reconocer letras mayúsculas y minúsculas. |
| RF-022 | El sistema deberá reconocer números. |
| RF-023 | El sistema deberá reconocer signos de puntuación y símbolos comunes. |
| RF-024 | El sistema deberá admitir palabras y secuencias manuscritas sin exigir confirmación carácter por carácter. |
| RF-025 | El sistema deberá actualizar resultados de reconocimiento progresivamente. |
| RF-026 | El sistema deberá diferenciar resultados provisionales y estabilizados. |
| RF-027 | El sistema deberá actualizar candidatos cuando se reciban nuevos trazos. |
| RF-028 | El sistema deberá evitar sobrescribir silenciosamente texto estabilizado. |
| RF-029 | El sistema deberá permitir perfiles de reconocimiento general y programación. |
| RF-030 | El perfil de programación deberá preservar símbolos y caracteres especiales relevantes para comandos y código. |

## 5. Gestos de escritura

| ID | Requisito |
|---|---|
| RF-031 | El sistema deberá permitir registrar un gesto personalizado para insertar espacios. |
| RF-032 | El sistema deberá reconocer el gesto separador durante la escritura. |
| RF-033 | El gesto separador deberá convertirse en un espacio y no aparecer como carácter en el texto final. |
| RF-034 | El sistema deberá permitir modificar y eliminar la plantilla del gesto separador. |
| RF-035 | El sistema deberá permitir reconocer un gesto manuscrito equivalente a Enter, basado en el símbolo ↵. |
| RF-036 | El gesto Enter deberá insertar un salto de línea en el campo de destino cuando el contexto lo permita. |
| RF-037 | El comportamiento de Enter deberá poder configurarse para evitar envíos o ejecuciones accidentales. |
| RF-038 | Los gestos personalizados deberán poder almacenarse localmente. |

## 6. Corrección y edición

| ID | Requisito |
|---|---|
| RF-039 | El sistema deberá mostrar candidatos alternativos cuando exista ambigüedad. |
| RF-040 | El usuario deberá poder seleccionar un candidato. |
| RF-041 | El usuario deberá poder corregir el texto reconocido mediante un mecanismo de edición. |
| RF-042 | El sistema deberá ofrecer deshacer y rehacer cuando sea técnicamente posible. |
| RF-043 | El sistema deberá proteger las correcciones manuales frente a actualizaciones automáticas posteriores. |
| RF-044 | El sistema deberá conservar un historial de cambios durante la sesión, según la política de privacidad definida. |

## 7. Integración con aplicaciones externas

| ID | Requisito |
|---|---|
| RF-045 | El sistema deberá introducir texto en el campo que tenga el foco. |
| RF-046 | El sistema deberá disponer de una integración específica para Android mediante un método de entrada compatible, evaluando `InputMethodService`. |
| RF-047 | El sistema deberá disponer de una integración específica para Windows. |
| RF-048 | La integración Windows deberá evaluar mecanismos de entrada de texto como Text Services Framework y alternativas apropiadas para el MVP. |
| RF-049 | El sistema deberá permitir escribir en campos de buscadores y navegadores compatibles. |
| RF-050 | El sistema deberá permitir escribir en terminales compatibles. |
| RF-051 | El sistema deberá permitir escribir en editores de código y procesadores de texto compatibles. |
| RF-052 | El sistema deberá mantener o recuperar correctamente el campo de destino durante la composición de texto. |
| RF-053 | El sistema deberá comunicar cuando una aplicación o control no admita la integración esperada. |

## 8. Requisitos de experiencia y configuración

| ID | Requisito |
|---|---|
| RF-054 | El usuario deberá poder configurar los gestos personalizados. |
| RF-055 | El usuario deberá poder seleccionar el perfil de escritura general o programación. |
| RF-056 | El usuario deberá poder activar y desactivar el modo escritura mediante la combinación definida del PR-03. |
| RF-057 | El sistema deberá mostrar una indicación del modo activo sin exigir una ventana de escritura separada. |
| RF-058 | El sistema deberá permitir ajustar parámetros de reconocimiento, como sensibilidad y tolerancia de gestos, cuando corresponda. |

## 9. Observaciones

- La captura global de movimientos no garantiza que los eventos del mouse puedan bloquearse o suprimirse en todas las plataformas.
- La ocultación del cursor es distinta de la captura de movimientos y debe probarse separadamente.
- El reconocimiento de palabras completas y progresivo es un objetivo, no una capacidad ya demostrada de Lipi, $Q u otra biblioteca.
- La compatibilidad con terminales debe probarse con cuidado, porque Enter puede ejecutar comandos.
