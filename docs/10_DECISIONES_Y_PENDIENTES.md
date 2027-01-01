# 10. Decisiones y pendientes

## 1. Decisiones acordadas

| ID | Decisión |
|---|---|
| D-001 | El objetivo es reemplazar la escritura convencional mediante teclado por escritura con el PR-03. |
| D-002 | El alcance incluye escritura general y programación, no solamente código. |
| D-003 | Las plataformas objetivo iniciales son Windows y Android. |
| D-004 | Se prioriza una arquitectura con núcleo compartido y adaptadores nativos. |
| D-005 | El PR-03 se tratará inicialmente como mouse óptico, no como digitalizador activo. |
| D-006 | Navegación y escritura serán modos separados. |
| D-007 | Ambos botones presionados simultáneamente durante 2 segundos alternan los modos. |
| D-008 | En navegación, el cursor es visible y el mouse opera normalmente. |
| D-009 | En escritura, se capturan las trayectorias y se oculta visualmente el cursor cuando sea posible. |
| D-010 | El botón izquierdo presionado y el movimiento generan un trazo. |
| D-011 | No se exigirá confirmar letra por letra. |
| D-012 | El reconocimiento será progresivo con estabilización. |
| D-013 | El separador de palabras será un gesto personalizado por el usuario. |
| D-014 | El salto de línea se indicará mediante un gesto basado en ↵. |
| D-015 | Se ofrecerán candidatos y edición directa para corregir errores. |
| D-016 | El texto reconocido se enviará al campo de destino que tenga el foco. |
| D-017 | La trayectoria del mouse puede capturarse aunque su cursor visual esté oculto. |
| D-018 | No se requiere una ventana de escritura flotante ni una superficie táctil en pantalla para dibujar: el usuario mueve el PR-03 sobre una superficie física compatible, incluso fuera de la pantalla. |
| D-019 | Se prioriza funcionamiento local, CPU y ausencia de servicios de IA en la nube. |

## 2. Decisiones técnicas provisionales

| ID | Propuesta | Estado |
|---|---|---|
| P-001 | Kotlin Multiplatform para lógica compartida | Por validar mediante PoC |
| P-002 | Compose Multiplatform para UI propia | Por validar |
| P-003 | Android `InputMethodService` para entrada de texto | Candidato principal |
| P-004 | Windows TSF para integración de texto | Candidato; evaluar complejidad |
| P-005 | Windows Raw Input para captura | Candidato; no garantiza supresión de eventos |
| P-006 | $Q para gestos geométricos | Candidato para gestos aislados |
| P-007 | Lipi Toolkit para escritura | Candidato; revisar mantenimiento, licencia y capacidad real |
| P-008 | Reconocimiento local compartido | Objetivo arquitectónico |

## 3. Pendientes críticos

### Hardware
- Confirmar cantidad y función de controles físicos de la unidad PR-03.
- Confirmar cómo se reportan los botones.
- Confirmar el comportamiento de la rueda.
- Confirmar qué evento genera el control DPI.
- Confirmar compatibilidad de receptor con Android/OTG.
- Medir frecuencia y pérdida de eventos.
- Confirmar si el dispositivo puede usarse sobre distintas superficies.

### Windows
- Determinar cómo capturar movimientos globales.
- Determinar cómo ocultar el cursor sin detener captura.
- Determinar cómo evitar clics y arrastres en otras aplicaciones.
- Determinar cómo preservar el foco del campo de texto.
- Comparar inserción de texto simple y TSF.
- Probar aplicaciones elevadas y terminales.

### Android
- Determinar cómo recibe eventos el método de entrada.
- Determinar si el receptor PR-03 funciona en la tablet concreta.
- Evaluar limitaciones de captura cuando otra aplicación está activa.
- Definir el comportamiento del IME y la superficie de escritura.

### Reconocimiento
- Elegir motor.
- Verificar reconocimiento de palabras completas.
- Verificar reconocimiento progresivo.
- Resolver segmentación de caracteres y trazos.
- Crear corpus de prueba.
- Medir precisión y latencia.
- Definir almacenamiento y formato de gestos personalizados.

### Experiencia
- Definir presentación de candidatos en aplicaciones externas.
- Definir política de Enter por contexto.
- Definir cómo se deshace texto ya insertado.
- Definir cómo se protege texto corregido.
- Definir indicador de modo activo sin interferir con el campo de destino.

## 4. Riesgos

1. **Captura global:** las plataformas pueden limitar la captura de eventos de otras aplicaciones.
2. **Supresión de eventos:** recibir eventos no implica impedir que el sistema los procese normalmente.
3. **Mouse relativo:** la trayectoria debe reconstruirse desde desplazamientos; no hay coordenadas absolutas de una punta digital.
4. **Segmentación:** el reconocimiento de palabras manuscritas requiere inferir límites entre caracteres y trazos.
5. **Reconocimiento progresivo:** no todos los motores aceptan trazos incompletos ni actualizan hipótesis incrementalmente.
6. **Terminales:** Enter puede ejecutar comandos y debe manejarse con protección.
7. **Foco:** una ventana o servicio de escritura no debe robar el foco del campo de destino.
8. **Compatibilidad:** algunas aplicaciones usan controles personalizados que pueden no aceptar inserción estándar de texto.

## 5. Próxima acción

Construir una prueba de concepto en Windows para validar, antes del reconocimiento:
- captura de movimientos y botones;
- combinación de dos segundos;
- ocultación y restauración del cursor;
- supresión o prevención de clics y arrastres no deseados;
- conservación del foco en una aplicación externa.

Solo después de demostrar estos puntos se debe invertir en el motor de reconocimiento completo.
