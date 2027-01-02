
import json
import math
from pathlib import Path

ARCHIVO = Path(__file__).resolve().parent / "trazos.json"

# Parámetros iniciales, pendientes de calibración.
MIN_PUNTOS = 15
MIN_VERTICAL = 70
MAX_HORIZONTAL_RATIO = 0.35
MIN_LONGITUD = 70
MIN_MONOTONIA = 0.70


def analizar_trazo(points):
    if len(points) < MIN_PUNTOS:
        return None

    try:
        coords = [
            (float(p["x"]), float(p["y"]))
            for p in points
        ]
    except (KeyError, TypeError, ValueError):
        return None

    if not all(
        math.isfinite(x) and math.isfinite(y)
        for x, y in coords
    ):
        return None

    xs = [p[0] for p in coords]
    ys = [p[1] for p in coords]

    dx = xs[-1] - xs[0]
    dy = ys[-1] - ys[0]

    ancho = max(xs) - min(xs)
    alto = max(ys) - min(ys)

    longitud = math.hypot(dx, dy)

    if alto < MIN_VERTICAL:
        return None

    if longitud < MIN_LONGITUD:
        return None

    if abs(dx) / alto > MAX_HORIZONTAL_RATIO:
        return None

    # En Windows, Y aumenta hacia abajo.
    if dy <= 0:
        return None

    # Comprueba que el movimiento sea predominantemente
    # descendente y no una trayectoria irregular.
    desplazamiento_vertical = 0

    for anterior, actual in zip(ys, ys[1:]):
        desplazamiento_vertical += max(
            0, actual - anterior
        )

    monotonia = desplazamiento_vertical / max(alto, 1)

    if monotonia < MIN_MONOTONIA:
        return None

    return {
        "accion": "ESPACIO",
        "puntos": len(points),
        "ancho": round(ancho, 2),
        "alto": round(alto, 2),
        "monotonia": round(monotonia, 3),
        "desplazamiento_x": round(dx, 2),
        "desplazamiento_y": round(dy, 2),
    }


def main():
    if not ARCHIVO.exists():
        raise FileNotFoundError(ARCHIVO)

    data = json.loads(
        ARCHIVO.read_text(encoding="utf-8")
    )

    strokes = data.get("strokes", [])

    print("\n===== CODEPEN GESTURE DETECTOR =====")
    print("Trazos:", len(strokes))

    for index, stroke in enumerate(strokes, 1):
        result = analizar_trazo(
            stroke.get("points", [])
        )

        if result:
            print(f"\nTrazo {index}: GESTO DETECTADO")
            print(json.dumps(result, indent=2))
        else:
            print(f"\nTrazo {index}: No reconocido como espacio")

    print("\nPrueba finalizada.")


if __name__ == "__main__":
    main()
