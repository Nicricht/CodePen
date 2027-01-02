
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

TRAZOS = BASE / "trazos.json"
GRUPOS = BASE / "grupos.json"
SALIDA = BASE / "plantillas.json"

PUNTOS_POR_TRAZO = 32

# Etiquetas confirmadas por el usuario.
ETIQUETAS = {
    1: "B",
    2: "i",
    3: "A"
}


def interpolar(a, b, factor):
    return (
        a[0] + (b[0] - a[0]) * factor,
        a[1] + (b[1] - a[1]) * factor
    )


def remuestrear(points, cantidad):
    if len(points) == 1:
        return [points[0]] * cantidad

    distancias = [0.0]

    for i in range(1, len(points)):
        a = points[i - 1]
        b = points[i]

        dx = b[0] - a[0]
        dy = b[1] - a[1]

        distancias.append(
            distancias[-1] + (dx * dx + dy * dy) ** 0.5
        )

    total = distancias[-1]

    if total == 0:
        return [points[0]] * cantidad

    resultado = []
    indice = 1

    for i in range(cantidad):
        objetivo = total * i / (cantidad - 1)

        while (
            indice < len(distancias) - 1
            and distancias[indice] < objetivo
        ):
            indice += 1

        anterior = indice - 1
        tramo = distancias[indice] - distancias[anterior]

        factor = (
            (objetivo - distancias[anterior]) / tramo
            if tramo else 0
        )

        resultado.append(
            interpolar(
                points[anterior],
                points[indice],
                factor
            )
        )

    return resultado


def normalizar(strokes):

    points = [
        p
        for stroke in strokes
        for p in stroke
    ]

    min_x = min(p[0] for p in points)
    max_x = max(p[0] for p in points)
    min_y = min(p[1] for p in points)
    max_y = max(p[1] for p in points)

    width = max(max_x - min_x, 1)
    height = max(max_y - min_y, 1)

    scale = max(width, height)

    return [
        [
            [
                round((x - min_x) / scale, 5),
                round((y - min_y) / scale, 5)
            ]
            for x, y in stroke
        ]
        for stroke in strokes
    ]


def main():

    data = json.loads(
        TRAZOS.read_text(encoding="utf-8")
    )

    grouping = json.loads(
        GRUPOS.read_text(encoding="utf-8")
    )

    templates = []

    for group in grouping["groups"]:

        group_id = group["candidate_id"]

        if group_id not in ETIQUETAS:
            continue

        selected = []

        for number in group["strokes"]:
            stroke = data["strokes"][number - 1]

            points = [
                (p["x"], p["y"])
                for p in stroke["points"]
            ]

            if not points:
                raise ValueError(
                    f"Trazo vacío: {number}"
                )

            selected.append(
                remuestrear(points, PUNTOS_POR_TRAZO)
            )

        template = {
            "character": ETIQUETAS[group_id],
            "stroke_count": len(selected),
            "points_per_stroke": PUNTOS_POR_TRAZO,
            "strokes": normalizar(selected)
        }

        templates.append(template)

    if len(templates) != len(ETIQUETAS):
        raise ValueError(
            "No se encontraron los tres grupos esperados."
        )

    result = {
        "project": "CodePen",
        "method": "normalized_geometric_templates",
        "templates": templates
    }

    temporary = SALIDA.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    temporary.replace(SALIDA)

    print("\n===== PLANTILLAS CODEPEN =====")

    for item in templates:
        print(
            "Caracter:", item["character"],
            "| Trazos:", item["stroke_count"]
        )

    print("\nPlantillas guardadas:", SALIDA)


if __name__ == "__main__":
    main()
