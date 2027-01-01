# 01. Visión del proyecto

## 1. Nombre

**CodePen Universal**

## 2. Propósito

Desarrollar una herramienta que permita reemplazar la escritura mediante teclado por escritura manuscrita realizada con un dispositivo apuntador, comenzando con el PR-03 PEN Mouse 2.4G Wireless.

El usuario debe poder seleccionar un campo de texto en cualquier aplicación compatible, activar el modo de escritura y dibujar palabras, números, signos y símbolos. CodePen interpretará los movimientos y enviará el texto reconocido directamente al campo que tenga el foco.

## 3. Problema que busca resolver

Los teclados convencionales requieren pulsar teclas individuales. CodePen busca permitir una interacción alternativa basada en trazos manuscritos, aprovechando el movimiento de un dispositivo con forma de lápiz.

La solución no debe limitarse a programar. Debe permitir escritura general y especializada.

## 4. Casos de uso

- Escribir consultas en Google u otros buscadores.
- Introducir direcciones URL en navegadores.
- Redactar mensajes y correos.
- Completar formularios.
- Escribir comandos en PowerShell, CMD o Bash.
- Escribir código en VS Code y otros IDE.
- Redactar documentos en procesadores de texto.

## 5. Plataformas objetivo

- Windows 10/11.
- Android.

La arquitectura debe permitir incorporar otras plataformas en el futuro, sin comprometer el primer prototipo.

## 6. Dispositivo inicial

PR-03 PEN Mouse 2.4G Wireless Pen-Shaped Mouse.

El dispositivo se considera inicialmente un mouse óptico con forma de lápiz. El sistema debe trabajar con las capacidades reales que exponga como dispositivo apuntador. No debe asumir presión, inclinación, coordenadas absolutas ni eventos propios de un lápiz activo.

## 7. Principios de diseño

1. **Escritura universal:** el texto debe poder introducirse en aplicaciones externas.
2. **Reconocimiento progresivo:** el resultado debe actualizarse mientras el usuario escribe.
3. **Escritura por palabras y trazos:** no se debe exigir confirmar cada letra individualmente.
4. **Control mediante gestos:** se utilizarán gestos configurables para espacios y saltos de línea.
5. **Funcionamiento local:** no depender de servicios de IA en la nube.
6. **Multiplataforma:** compartir la mayor cantidad viable de lógica.
7. **Corrección controlada:** las correcciones manuales no deben ser sobrescritas silenciosamente.
8. **Compatibilidad honesta:** las funciones deben probarse en cada sistema operativo y aplicación.

## 8. Fuera del alcance inicial

- Reconocimiento de voz.
- Dependencia de servicios de reconocimiento en la nube.
- Requerir un lápiz activo para la primera versión.
- Desarrollar un IDE completo como objetivo principal.
- Garantizar compatibilidad universal con todas las aplicaciones sin pruebas.

## 9. Resultado esperado del MVP

Un prototipo que, como mínimo en Windows, permita:

1. Capturar los movimientos y botones del PR-03.
2. Alternar entre navegación y escritura.
3. Reconstruir trazos mediante movimientos relativos.
4. Reconocer un conjunto inicial de caracteres y palabras.
5. Insertar el texto en un campo externo compatible.
6. Evitar clics, arrastres y ejecuciones accidentales.
7. Operar sin conexión a Internet.
