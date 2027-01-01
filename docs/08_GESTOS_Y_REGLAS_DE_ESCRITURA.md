# 08. Gestos y reglas de escritura

## 1. Objetivo

Definir los gestos que permiten introducir espacios y saltos de línea sin utilizar teclas convencionales.

## 2. Separador de palabras personalizado

El usuario podrá registrar un símbolo propio mediante una secuencia de trazos.

Reglas:
- El gesto se configura antes de utilizarlo.
- Se almacena una plantilla local.
- Al reconocerlo durante escritura, se inserta un espacio.
- El gesto no aparece como carácter en el texto final.
- El sistema debe distinguirlo de caracteres y símbolos ordinarios.
- El usuario podrá volver a registrar, modificar o eliminar el gesto.

El símbolo exacto no está definido todavía: será personalizado.

## 3. Gesto Enter

El usuario utilizará un gesto manuscrito basado en el símbolo ↵.

Reglas:
- Se registrará una plantilla del gesto.
- Al reconocerlo, se solicitará insertar un salto de línea.
- No se debe asumir que Enter siempre significa lo mismo en todas las aplicaciones.
- En terminales, Enter puede ejecutar un comando.
- En aplicaciones de mensajería, Enter puede enviar un mensaje.
- El comportamiento debe configurarse para evitar acciones accidentales.

## 4. Pausas y segmentación

Las pausas no serán el mecanismo principal para insertar espacios. El separador personalizado indicará explícitamente el límite entre palabras.

El reconocedor podrá utilizar información temporal como una característica auxiliar, pero no deberá insertar espacios únicamente porque el usuario se detuvo.

## 5. Escritura de palabras completas

El usuario no quiere dibujar y confirmar una letra a la vez.

El sistema deberá:
- Recibir secuencias de trazos.
- Agrupar trazos para reconocer caracteres y palabras.
- Actualizar resultados progresivamente.
- Permitir que el usuario continúe una palabra antes de estabilizarla.
- Utilizar el gesto separador para cerrar explícitamente una palabra.

## 6. Saltos de línea e indentación

El gesto ↵ genera un salto de línea. En el perfil de programación, la indentación podrá gestionarse mediante reglas del editor o del contexto cuando exista integración suficiente.

No se debe asumir que el usuario tiene que dibujar espacios de indentación manualmente. Tampoco se debe aplicar indentación automática en escritura general.

La indentación automática de Python es una función posterior y contextual, no una regla universal de CodePen.

## 7. Reglas de salida de texto

- El gesto separador se transforma en espacio.
- El gesto Enter se transforma en salto de línea o acción configurable.
- Los caracteres ordinarios se insertan como texto.
- Los símbolos de programación deben preservarse exactamente.
- Las correcciones manuales deben tener prioridad sobre el reconocimiento automático.
