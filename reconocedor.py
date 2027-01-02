
import json
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent

TEMPLATES_FILE = BASE / "plantillas.json"
TRACES_FILE = BASE / "trazos.json"
GROUPS_FILE = BASE / "grupos.json"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def normalize_strokes(strokes):
    points = [
        p for stroke in strokes
        for p in stroke["points"]
    ]

    if not points:
        raise ValueError("Grupo sin puntos.")

    min_x = min(p["x"] for p in points)
    max_x = max(p["x"] for p in points)
    min_y = min(p["y"] for p in points)
    max_y = max(p["y"] for p in points)

    scale = max(max_x - min_x, max_y - min_y, 1)

    result = []

    for stroke in strokes:
        result.append([
            (
                (p["x"] - min_x) / scale,
                (p["y"] - min_y) / scale
            )
            for p in stroke["points"]
        ])

    return result


def point_distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def dtw(sequence_a, sequence_b):
    if not sequence_a or not sequence_b:
        return float("inf")

    rows = len(sequence_a)
    cols = len(sequence_b)

    previous = [float("inf")] * (cols + 1)
    previous[0] = 0.0

    for i in range(1, rows + 1):
        current = [float("inf")] * (cols + 1)

        for j in range(1, cols + 1):
            cost = point_distance(
                sequence_a[i - 1],
                sequence_b[j - 1]
            )

            current[j] = cost + min(
                previous[j],
                current[j - 1],
                previous[j - 1]
            )

        previous = current

    return previous[cols] / (rows + cols)


def compare(candidate, template):
    if len(candidate) != len(template):
        return float("inf")

    scores = []

    for stroke_a, stroke_b in zip(candidate, template):
        scores.append(dtw(stroke_a, stroke_b))

    return sum(scores) / len(scores)


def main():
    templates_data = load_json(TEMPLATES_FILE)
    traces_data = load_json(TRACES_FILE)
    groups_data = load_json(GROUPS_FILE)

    templates = templates_data["templates"]
    traces = traces_data["strokes"]
    groups = groups_data["groups"]

    print("\n===== CODEPEN DTW RECOGNIZER =====")

    for group in groups:
        selected = [
            traces[number - 1]
            for number in group["strokes"]
        ]

        candidate = normalize_strokes(selected)

        results = []

        for template in templates:
            if len(selected) != template["stroke_count"]:
                continue

            reference = template["strokes"]

            score = compare(candidate, reference)

            results.append((
                score,
                template["character"]
            ))

        print(
            f"\nGrupo {group['candidate_id']} "
            f"| Trazos: {group['strokes']}"
        )

        if not results:
            print("  Sin plantilla compatible.")
            continue

        results.sort(key=lambda item: item[0])

        for score, character in results:
            print(
                f"  {character}: distancia DTW={score:.5f}"
            )

        best_score, best_character = results[0]

        print(
            f"  Candidato mas cercano: {best_character}"
        )

    print("\nComparacion DTW finalizada.")
    print("Las predicciones aun no estan validadas.")


if __name__ == "__main__":
    main()
