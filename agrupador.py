
import json
import math
import statistics
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "trazos.json"
OUTPUT = BASE / "grupos.json"

FACTOR_PROXIMIDAD = 0.30


def bounding_box(stroke):
    points = stroke["points"]

    return (
        min(p["x"] for p in points),
        min(p["y"] for p in points),
        max(p["x"] for p in points),
        max(p["y"] for p in points)
    )


def distance(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0)
    dy = max(a[1] - b[3], b[1] - a[3], 0)
    return math.hypot(dx, dy)


def main():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    strokes = data["strokes"]

    if not strokes or any(not s["points"] for s in strokes):
        raise SystemExit("Hay trazos vacíos o no existen trazos.")

    boxes = [bounding_box(s) for s in strokes]

    heights = [
        b[3] - b[1] for b in boxes
        if b[3] > b[1]
    ]

    if not heights:
        raise SystemExit("No hay dimensiones suficientes.")

    threshold = max(
        12,
        statistics.median(heights) * FACTOR_PROXIMIDAD
    )

    # Matriz de distancias.
    distances = [
        [distance(a, b) for b in boxes]
        for a in boxes
    ]

    # Cada trazo comienza en su propio grupo.
    clusters = [[i] for i in range(len(strokes))]

    while True:
        best = None

        for i in range(len(clusters)):
            for j in range(i + 1, len(clusters)):

                # Distancia máxima entre todos los pares.
                separation = max(
                    distances[a][b]
                    for a in clusters[i]
                    for b in clusters[j]
                )

                if separation <= threshold:
                    if best is None or separation < best[0]:
                        best = (separation, i, j)

        if best is None:
            break

        _, i, j = best

        clusters[i].extend(clusters[j])
        del clusters[j]

    groups = []

    for number, cluster in enumerate(clusters, 1):
        groups.append({
            "candidate_id": number,
            "strokes": [i + 1 for i in cluster],
            "status": "pending_review"
        })

    connections = []

    for i in range(len(strokes)):
        for j in range(i + 1, len(strokes)):
            if distances[i][j] <= threshold:
                connections.append({
                    "stroke_a": i + 1,
                    "stroke_b": j + 1,
                    "distance": round(distances[i][j], 2)
                })

    result = {
        "project": "CodePen",
        "method": "complete_link_spatial",
        "threshold": round(threshold, 2),
        "groups": groups,
        "connections": connections,
        "warning": "Los grupos son candidatos, no caracteres reconocidos."
    }

    OUTPUT.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n===== CODEPEN GROUPER V2 =====")
    print("Trazos:", len(strokes))
    print("Distancia maxima:", round(threshold, 2))

    for group in groups:
        print(
            "Grupo", group["candidate_id"],
            "->", group["strokes"]
        )

    print("Total de grupos:", len(groups))
    print("Archivo:", OUTPUT)


if __name__ == "__main__":
    main()
