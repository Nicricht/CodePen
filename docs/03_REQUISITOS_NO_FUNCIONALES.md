# 03. Requisitos no funcionales

## 1. Rendimiento

| ID | Requisito |
|---|---|
| RNF-001 | El reconocimiento deberá ejecutarse localmente en CPU en el MVP. |
| RNF-002 | El sistema no deberá requerir GPU dedicada. |
| RNF-003 | La interfaz deberá responder con fluidez durante la captura de trazos. |
| RNF-004 | La latencia entre la recepción de trazos y la actualización del texto deberá medirse y optimizarse. |
| RNF-005 | El motor deberá evitar reprocesar innecesariamente toda la sesión cuando se añadan nuevos trazos. |
| RNF-006 | El uso de memoria y almacenamiento deberá mantenerse reducido y medirse en equipos reales. |

## 2. Funcionamiento local y privacidad

| ID | Requisito |
|---|---|
| RNF-007 | El reconocimiento deberá funcionar sin conexión a Internet. |
| RNF-008 | No se deberán enviar trazos ni texto a servicios de IA en la nube. |
| RNF-009 | Los documentos y configuraciones deberán almacenarse localmente, salvo decisión explícita del usuario. |
| RNF-010 | La aplicación deberá minimizar la conservación de texto sensible y ofrecer controles para limpiar datos de sesión. |

## 3. Portabilidad y mantenibilidad

| ID | Requisito |
|---|---|
| RNF-011 | La lógica de reconocimiento, normalización y gestos deberá compartirse entre plataformas cuando sea viable. |
| RNF-012 | La captura de entrada y la integración con el sistema operativo deberán aislarse mediante adaptadores. |
| RNF-013 | El núcleo compartido no deberá depender directamente de APIs exclusivas de Windows o Android. |
| RNF-014 | Los módulos deberán contar con pruebas unitarias. |
| RNF-015 | Las dependencias deberán tener licencias compatibles con la distribución prevista. |
| RNF-016 | Las versiones y dependencias deberán documentarse y mantenerse reproducibles. |

## 4. Usabilidad y accesibilidad

| ID | Requisito |
|---|---|
| RNF-017 | El cambio entre navegación y escritura deberá ser predecible y consistente. |
| RNF-018 | El sistema deberá indicar claramente el modo activo. |
| RNF-019 | El usuario deberá poder cancelar el modo escritura de forma segura. |
| RNF-020 | Los errores de reconocimiento deberán poder corregirse sin perder el texto ya escrito. |
| RNF-021 | Los gestos personalizados deberán ser configurables y tolerantes a pequeñas variaciones de ejecución. |

## 5. Compatibilidad

| ID | Requisito |
|---|---|
| RNF-022 | La aplicación deberá diseñarse para Windows 10/11 y Android. |
| RNF-023 | La compatibilidad deberá validarse por sistema operativo, dispositivo y aplicación de destino. |
| RNF-024 | El sistema deberá funcionar con dispositivos que entreguen eventos estándar de mouse, aunque no proporcionen presión o inclinación. |
| RNF-025 | Las capacidades avanzadas del hardware deberán tratarse como opcionales. |
| RNF-026 | La aplicación deberá manejar de forma segura la pérdida de conexión del dispositivo. |

## 6. Seguridad y robustez

| ID | Requisito |
|---|---|
| RNF-027 | La captura de entrada no deberá generar comandos, envíos o clics accidentales. |
| RNF-028 | El sistema deberá recuperar el modo navegación si el servicio de escritura falla. |
| RNF-029 | La integración deberá respetar los permisos y restricciones de cada sistema operativo. |
| RNF-030 | El sistema deberá evitar interceptar información de otras aplicaciones que no sea necesaria para la escritura. |

## 7. Métricas que deberán establecerse experimentalmente

No se fijan cifras de rendimiento sin mediciones. La prueba de concepto deberá medir:

- Latencia de reconocimiento.
- Precisión por carácter, palabra y símbolo.
- Tasa de correcciones.
- Uso máximo y promedio de RAM.
- Consumo de CPU.
- Tiempo de inicio.
- Compatibilidad de inserción por aplicación.
- Pérdida de eventos durante movimientos rápidos.
