
import asyncio
import json
import math
from pathlib import Path

from winrt.windows.foundation import Point
from winrt.windows.ui.input.inking import (
    InkRecognizerContainer,
    InkStrokeContainer,
    InkStrokeBuilder,
    InkRecognitionTarget,
)


BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "trazos.json"


def cargar_trazos():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"No se encuentra el archivo: {INPUT_FILE}"
        )

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    strokes = data.get("strokes")

    if not isinstance(strokes, list) or not strokes:
        raise ValueError("No hay trazos en trazos.json")

    valid_strokes = []

    for index, stroke in enumerate(strokes, 1):
        points = stroke.get("points", [])

        valid_points = []

        for point in points:
            try:
                x = float(point["x"])
                y = float(point["y"])

                if math.isfinite(x) and math.isfinite(y):
                    valid_points.append((x, y))

            except (KeyError, TypeError, ValueError):
                continue

        if len(valid_points) >= 2:
            valid_strokes.append(valid_points)
        else:
            print(f"Trazo {index} omitido: puntos insuficientes.")

    if not valid_strokes:
        raise ValueError("No hay trazos válidos para reconocer.")

    return valid_strokes


def normalizar_trazos(strokes):
    all_points = [
        point
        for stroke in strokes
        for point in stroke
    ]

    min_x = min(x for x, y in all_points)
    max_x = max(x for x, y in all_points)
    min_y = min(y for x, y in all_points)
    max_y = max(y for x, y in all_points)

    width = max(max_x - min_x, 1.0)
    height = max(max_y - min_y, 1.0)

    scale = 1000.0 / max(width, height)

    normalized = []

    for stroke in strokes:
        normalized_stroke = []

        for x, y in stroke:
            normalized_stroke.append(
                Point(
                    (x - min_x) * scale + 50.0,
                    (y - min_y) * scale + 50.0
                )
            )

        normalized.append(normalized_stroke)

    return normalized


def seleccionar_reconocedor(recognizers):
    for recognizer in recognizers:
        name = recognizer.name

        if "Argentina" in name:
            return recognizer

    for recognizer in recognizers:
        if "Español" in recognizer.name:
            return recognizer

    raise RuntimeError(
        "No se encontró un reconocedor español."
    )


async def main():
    print("\n===== CODEPEN WINDOWS INK TEST =====")

    strokes = cargar_trazos()

    print(f"Trazos cargados: {len(strokes)}")

    normalized = normalizar_trazos(strokes)

    recognizer_container = InkRecognizerContainer()
    recognizers = recognizer_container.get_recognizers()

    if not recognizers:
        raise RuntimeError(
            "Windows no tiene reconocedores disponibles."
        )

    recognizer = seleccionar_reconocedor(recognizers)

    print(f"Motor seleccionado: {recognizer.name}")

    recognizer_container.set_default_recognizer(recognizer)

    stroke_container = InkStrokeContainer()
    builder = InkStrokeBuilder()

    for points in normalized:
        ink_stroke = builder.create_stroke(points)
        stroke_container.add_stroke(ink_stroke)

    print(f"Trazo enviados a Windows: {len(normalized)}")
    print("\nReconociendo escritura...")

    results = await asyncio.wait_for(
        recognizer_container.recognize_async(
            stroke_container,
            InkRecognitionTarget.ALL
        ),
        timeout=20
    )

    if not results:
        print("\nWindows no reconoció texto.")
        return

    print("\n===== RESULTADOS =====")

    for index, result in enumerate(results, 1):
        candidates = result.get_text_candidates()

        print(f"\nPalabra o resultado {index}:")

        if not candidates:
            print("Sin candidatos.")
            continue

        for candidate_index, candidate in enumerate(
            candidates[:5], 1
        ):
            print(f"{candidate_index}. {candidate}")

    print("\nReconocimiento finalizado.")


if __name__ == "__main__":
    try:
        asyncio.run(main())

    except Exception as error:
        print("\nERROR EN EL RECONOCIMIENTO")
        print(type(error).__name__, error)
