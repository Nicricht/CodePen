# 09. Plan de desarrollo y validación

## 1. Estrategia

No comenzar por la aplicación completa. Primero validar la viabilidad del PR-03 como fuente de trayectorias y comprobar que el sistema puede integrarse con una aplicación externa sin interferir con ella.

## 2. Fase 0: inventario del hardware

Objetivos:
- Conectar el PR-03 a Windows.
- Identificar el dispositivo.
- Registrar eventos de movimiento.
- Registrar botones y rueda.
- Comprobar qué eventos genera el control DPI.
- Determinar si se pierden muestras en movimientos rápidos.

Entregable: informe de capacidades reales de la unidad.

## 3. Fase 1: prueba de concepto Windows

Desarrollar una herramienta mínima que:
- Detecte el PR-03.
- Capture X/Y y botones.
- Implemente el cambio de modo con ambos botones durante 2 segundos.
- Oculte y restaure el cursor.
- Registre trayectorias al mantener el botón izquierdo.
- Compruebe si se pueden evitar clics y arrastres en otras aplicaciones.
- Mantenga el foco de una aplicación de prueba.

Entregable: demostración de captura y control de eventos.

## 4. Fase 2: modelo común y trazos

- Definir `InputSample`.
- Implementar normalización.
- Implementar `StrokeEngine`.
- Probar trayectorias sintéticas.
- Crear pruebas automatizadas para límites de trazos, botones y cambios de modo.

Entregable: núcleo de entrada compartido.

## 5. Fase 3: reconocimiento

- Evaluar algoritmos y bibliotecas.
- Crear un conjunto de muestras etiquetadas.
- Medir precisión y latencia.
- Implementar reconocimiento de símbolos personalizados.
- Implementar reconocimiento incremental cuando la tecnología elegida lo permita.

Entregable: prototipo de reconocimiento local.

## 6. Fase 4: gestos y texto

- Registrar separador personalizado.
- Registrar gesto Enter.
- Componer texto.
- Implementar candidatos.
- Implementar corrección y protección de cambios manuales.

Entregable: motor de escritura.

## 7. Fase 5: integración externa Windows

- Insertar texto en un campo de prueba.
- Validar buscador del navegador.
- Validar editor de texto.
- Validar VS Code.
- Validar PowerShell y CMD.
- Probar Enter sin ejecutar comandos accidentalmente.
- Evaluar TSF y mecanismos alternativos.

Entregable: MVP de escritura universal Windows.

## 8. Fase 6: Android

- Probar conexión del PR-03 mediante receptor compatible/OTG.
- Medir eventos reales.
- Implementar método de entrada.
- Validar el área de entrada y el foco.
- Probar campos de texto de distintas aplicaciones.
- Documentar límites de captura global.

Entregable: MVP Android dentro de las capacidades permitidas por el sistema.

## 9. Fase 7: optimización

Medir:
- Precisión por carácter y palabra.
- Latencia.
- CPU y RAM.
- Consumo de almacenamiento.
- Pérdida de eventos.
- Compatibilidad por aplicación.
- Recuperación tras desconexión o error.

## 10. Criterios de aceptación del primer prototipo

1. El PR-03 genera eventos de entrada capturables.
2. La combinación de ambos botones durante 2 segundos alterna el modo una sola vez.
3. El sistema captura trazos con botón izquierdo presionado.
4. El cursor se puede ocultar y restaurar sin perder los eventos.
5. La escritura no provoca clics o arrastres no deseados en la aplicación de destino.
6. Un conjunto inicial de trazos puede reconocerse localmente.
7. El texto se introduce en un campo externo de prueba.
8. El sistema vuelve a navegación sin dejar bloqueado el mouse.

## 11. Regla de avance

No avanzar a reconocimiento complejo hasta validar captura, cambio de modo y control de eventos. No declarar soporte Android o Windows hasta completar pruebas en cada plataforma.
