# 05. Especificación de interacción: PR-03

## 1. Propósito

Definir cómo se utilizará el PR-03 PEN Mouse 2.4G Wireless para alternar entre navegación y escritura manuscrita.

## 2. Capacidades asumidas y pendientes

El dispositivo se considera inicialmente un mouse óptico con forma de lápiz que transmite eventos de apuntador mediante un receptor inalámbrico de 2,4 GHz.

La información comercial consultada anteriormente describía dos botones principales, una rueda y un control DPI. Esta distribución debe verificarse en la unidad física y en los eventos que expone el sistema operativo.

No se debe asumir:
- Presión de lápiz.
- Inclinación.
- Coordenadas absolutas.
- Sensor de contacto de punta.
- Botones programables.
- Un tercer botón de rueda independiente sin comprobarlo.

## 3. Modos

### Modo navegación

- El PR-03 funciona como mouse convencional.
- El cursor es visible.
- Los movimientos controlan el puntero.
- Los clics conservan su comportamiento normal.

### Modo escritura

- El sistema captura la trayectoria del puntero.
- El cursor se oculta visualmente cuando sea posible.
- Los movimientos se interpretan como trazos cuando el botón izquierdo está presionado.
- El texto reconocido se envía al campo de destino.
- No se debe confundir ocultar el cursor con bloquear o dejar de recibir eventos.

## 4. Combinación de cambio de modo

La combinación definida es mantener presionados simultáneamente los botones izquierdo y derecho durante 2.000 ms.

Reglas:

1. Se detecta la pulsación del primer botón.
2. Se espera la pulsación del segundo.
3. Cuando ambos están presionados, comienza el contador.
4. Si cualquiera se libera antes de 2.000 ms, se cancela.
5. Si ambos permanecen presionados durante 2.000 ms, se cambia de modo una sola vez.
6. La combinación no debe repetirse mientras los botones continúen presionados.
7. Se debe evitar que la combinación produzca clic derecho, selección o arrastre no deseado.
8. Se deben finalizar o cancelar los trazos pendientes al cambiar de modo.

La tolerancia entre la primera y segunda pulsación podrá configurarse tras las pruebas ergonómicas.

## 5. Dibujo de trazos

Regla inicial:

- Botón izquierdo presionado + movimiento: capturar trayectoria.
- Botón izquierdo liberado: finalizar el trazo actual.
- Movimiento sin botón izquierdo: no añadir puntos al trazo.
- Combinación de ambos botones: evaluar cambio de modo antes de interpretar el evento como trazo.

La rueda y el control DPI conservarán sus funciones físicas hasta que las pruebas permitan definir otras acciones.

## 6. Cursor

En modo escritura:
- Ocultar la representación visual del cursor cuando la plataforma lo permita.
- Mantener la captura interna de la trayectoria.
- No asumir que ocultar el cursor suprime eventos de mouse.
- No asumir que una API de captura también bloquea eventos de clic/arrastre.

En modo navegación:
- Restaurar cursor y comportamiento normal.

## 7. Riesgos de interacción

- Los eventos del PR-03 pueden seguir afectando la aplicación de destino si no se suprimen correctamente.
- Captura global, ocultación del cursor y supresión de eventos son problemas independientes.
- En Windows se deberá investigar Raw Input y mecanismos adicionales.
- En Android se deberán evaluar las restricciones de captura de entrada global.
- La combinación de botones puede ser interceptada o interpretada por el sistema operativo o la aplicación.

## 8. Pruebas obligatorias

- Confirmar eventos de ambos botones.
- Confirmar el tiempo real entre eventos.
- Confirmar si la rueda produce eventos de clic y desplazamiento.
- Confirmar el evento generado por el botón DPI.
- Medir pérdida de muestras en movimientos rápidos.
- Verificar que el cambio de modo no produzca clics o arrastres.
- Verificar que el cursor se pueda ocultar y restaurar.
- Verificar que la trayectoria siga disponible con el cursor oculto.
