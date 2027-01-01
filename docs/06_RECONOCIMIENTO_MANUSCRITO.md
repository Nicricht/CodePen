# 06. Reconocimiento manuscrito

## 1. Objetivo

Transformar trayectorias capturadas desde el PR-03 en texto digital, con actualización progresiva y sin exigir confirmación letra por letra.

## 2. Entrada del reconocedor

El reconocedor recibirá:
- Secuencias ordenadas de coordenadas.
- Marcas de tiempo.
- Límites entre trazos.
- Estado de botones.
- Información opcional del dispositivo.

Como el PR-03 es un mouse relativo, las trayectorias deberán reconstruirse en un espacio virtual de escritura. La aplicación tendrá que definir escalado, límites, velocidad y tratamiento de desplazamientos.

## 3. Comportamiento esperado

El usuario dibuja palabras o secuencias manuscritas. CodePen:
1. Captura los trazos.
2. Los procesa y normaliza.
3. Estima la segmentación entre caracteres y palabras.
4. Produce candidatos de reconocimiento.
5. Actualiza el texto provisional.
6. Estabiliza el resultado cuando exista evidencia suficiente o una señal explícita, como el gesto separador.
7. Envía el texto al campo activo.

No se debe requerir confirmación individual de cada carácter.

## 4. Reconocimiento progresivo

Se distinguen tres estados conceptuales:

- **Provisional:** interpretación que puede cambiar con nuevos trazos.
- **Candidato:** una o varias interpretaciones con confianza asociada.
- **Estabilizado:** texto confirmado que no debe cambiar silenciosamente.

El símbolo separador personalizado será una señal explícita para cerrar una palabra. No se debe depender exclusivamente de pausas temporales para separar palabras.

## 5. Reconocimiento general y de programación

### Perfil general
- Letras.
- Números.
- Palabras.
- Puntuación.
- Signos comunes.
- Espacios y saltos de línea.

### Perfil programación
- Letras y números.
- Paréntesis, corchetes y llaves.
- Comillas.
- Operadores.
- Puntos, comas, dos puntos y punto y coma.
- Barras, barras invertidas y símbolos especiales.
- Comandos y texto literal sin autocorrecciones gramaticales destructivas.

Los perfiles compartirán el procesamiento geométrico, pero podrán utilizar vocabularios, candidatos y reglas contextuales diferentes.

## 6. Candidatos y correcciones

Cuando exista ambigüedad, se mostrarán alternativas. El usuario podrá seleccionar una interpretación o corregir el texto directamente.

Una modificación manual deberá marcarse como protegida para que el reconocedor no la reemplace automáticamente.

El mecanismo exacto para presentar candidatos en aplicaciones externas está pendiente: puede requerir UI de composición propia, según la plataforma.

## 7. Tecnologías candidatas

### $Q Recognizer
Algoritmo geométrico de reconocimiento de gestos basado en nubes de puntos. Puede servir para gestos personalizados o símbolos aislados. No debe considerarse por sí solo un reconocedor de escritura cursiva continua o palabras completas.

Referencia: https://depts.washington.edu/ilab/proj/dollar/qdollar.html

### Lipi Toolkit
Proyecto de reconocimiento de escritura manuscrita con código histórico y componentes para distintas plataformas. Deben comprobarse mantenimiento, compilación actual, licencias, modelos, idiomas y capacidad real de reconocimiento de palabras.

Referencia: https://lipitk.sourceforge.net/

La adopción de cualquiera de estas alternativas depende de pruebas. No se ha seleccionado todavía un motor definitivo.

## 8. Métricas

El banco de pruebas deberá medir:
- Precisión de caracteres.
- Precisión de palabras.
- Precisión de símbolos de programación.
- Tasa de sustitución, inserción y eliminación.
- Latencia de actualización.
- Correcciones por palabra.
- Rendimiento en escritura impresa y cursiva, si se admite.
- Rendimiento con distintos tamaños y velocidades de movimiento.

## 9. Datos de prueba

Se deberá crear un conjunto de trazos etiquetados, con consentimiento del usuario, que incluya:
- Letras aisladas.
- Palabras frecuentes.
- Palabras técnicas.
- Números.
- Puntuación.
- Símbolos de programación.
- Separador personalizado.
- Gesto Enter.
- Frases generales.
- Comandos de terminal.

Los datos deberán almacenarse localmente y documentarse.
