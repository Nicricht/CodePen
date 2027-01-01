# CodePen Universal

**Documentación inicial del proyecto**

CodePen es una propuesta de sistema de escritura manuscrita universal que busca reemplazar la entrada convencional mediante teclado por movimientos realizados con un dispositivo apuntador, comenzando por el **PR-03 PEN Mouse 2.4G Wireless Pen-Shaped Mouse**.

El usuario selecciona un campo de texto en una aplicación, activa el modo de escritura y dibuja sobre una superficie física cualquiera en la que el sensor óptico del dispositivo pueda funcionar. CodePen captura la trayectoria del puntero, reconoce la escritura y entrega el texto al campo activo.

El objetivo es admitir aplicaciones generales y de programación, por ejemplo buscadores, navegadores, terminales, mensajería, procesadores de texto y editores de código.

## Estado del proyecto

Esta documentación recoge las decisiones y propuestas discutidas hasta el 1 de enero de 2027. **No representa una implementación ya construida ni una compatibilidad de hardware/software ya demostrada.**

- Estado: diseño y especificación inicial.
- Primera plataforma de prueba recomendada: Windows 10/11.
- Segunda plataforma objetivo: Android.
- Restricciones: funcionamiento local, CPU, sin servicios de IA en la nube y preferencia por software gratuito y abierto.
- Dispositivo inicial de validación: PR-03 PEN Mouse 2.4G Wireless.

## Documentación

| Archivo | Contenido |
|---|---|
| `docs/01_VISION_DEL_PROYECTO.md` | Propósito, alcance y objetivos. |
| `docs/02_REQUISITOS_FUNCIONALES.md` | Funciones que debe ofrecer el sistema. |
| `docs/03_REQUISITOS_NO_FUNCIONALES.md` | Rendimiento, privacidad, portabilidad y restricciones. |
| `docs/04_ARQUITECTURA.md` | Arquitectura propuesta y módulos. |
| `docs/05_ESPECIFICACION_INTERACCION_PR03.md` | Modos, botones y captura del PR-03. |
| `docs/06_RECONOCIMIENTO_MANUSCRITO.md` | Trazos, reconocimiento progresivo y correcciones. |
| `docs/07_COMPATIBILIDAD_MULTIPLATAFORMA.md` | Integración Windows y Android. |
| `docs/08_GESTOS_Y_REGLAS_DE_ESCRITURA.md` | Separador personalizado, Enter y reglas de escritura. |
| `docs/09_PLAN_DE_DESARROLLO.md` | Etapas, pruebas y criterios de aceptación. |
| `docs/10_DECISIONES_Y_PENDIENTES.md` | Decisiones registradas, riesgos y asuntos por validar. |

## Principio fundamental

> CodePen no es un editor de código con reconocimiento manuscrito. Es un sistema de entrada de texto manuscrito que pretende reemplazar el teclado convencional y entregar texto a la aplicación que tenga el foco.

## Advertencia técnica

El PR-03 es descrito comercialmente como un mouse con forma de lápiz. No debe suponerse que es un digitalizador activo: presión, inclinación, coordenadas absolutas y detección de contacto no están garantizadas. La primera prueba debe medir los eventos reales que entrega la unidad.

La captura global de movimientos, ocultación del cursor, prevención de clics/arrastres y escritura en aplicaciones externas son problemas distintos y deben validarse por plataforma.
