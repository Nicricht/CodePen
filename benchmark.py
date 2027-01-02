
import json
import math
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
RECORDER = BASE / "stroke_recorder.py"
CAPTURE = BASE / "trazos.json"
DATABASE = BASE / "benchmark_dataset.json"

CATEGORIES = {
    "1": "LETRA",
    "2": "NUMERO",
    "3": "SIMBOLO",
    "4": "COMANDO"
}


def load_database():
    if not DATABASE.exists():
        return {
            "project": "CodePen Character Benchmark",
            "version": 1,
            "samples": []
        }

    with DATABASE.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data.get("samples"), list):
        raise ValueError("El archivo de muestras tiene un formato incorrecto.")

    return data


def load_capture():
    if not CAPTURE.exists():
        raise FileNotFoundError("No se encontró trazos.json.")

    with CAPTURE.open("r", encoding="utf-8") as f:
        data = json.load(f)

    strokes = data.get("strokes")

    if not isinstance(strokes, list) or not strokes:
        raise ValueError("La captura no contiene trazos.")

    for stroke in strokes:
        points = stroke.get("points", [])

        if not points:
            raise ValueError("Se encontró un trazo sin puntos.")

        for point in points:
            if "x" not in point or "y" not in point:
                raise ValueError("Hay puntos sin coordenadas X/Y.")

    return strokes


def calculate_features(strokes):
    points = [
        p
        for stroke in strokes
        for p in stroke["points"]
    ]

    xs = [float(p["x"]) for p in points]
    ys = [float(p["y"]) for p in points]

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    width = max_x - min_x
    height = max_y - min_y

    path_length = 0.0

    for stroke in strokes:
        stroke_points = stroke["points"]

        for a, b in zip(stroke_points, stroke_points[1:]):
            dx = float(b["x"]) - float(a["x"])
            dy = float(b["y"]) - float(a["y"])
            path_length += math.hypot(dx, dy)

    displacement = math.hypot(
        xs[-1] - xs[0],
        ys[-1] - ys[0]
    )

    diagonal = math.hypot(width, height)

    return {
        "stroke_count": len(strokes),
        "point_count": len(points),
        "width": round(width, 3),
        "height": round(height, 3),
        "aspect_ratio": round(
            width / height if height else 0.0, 5
        ),
        "path_length": round(path_length, 3),
        "diagonal": round(diagonal, 3),
        "displacement": round(displacement, 3),
        "path_to_diagonal": round(
            path_length / diagonal if diagonal else 0.0, 5
        )
    }


def collect_sample(database):
    print("\n===== NUEVA MUESTRA =====")

    for key, category in CATEGORIES.items():
        print(f"{key}. {category}")

    category_key = input("Categoría: ").strip()

    if category_key not in CATEGORIES:
        print("Categoría no válida.")
        return

    label = input(
        "Etiqueta exacta (ej. A, 7, +, ENTER): "
    ).strip()

    if not label:
        print("La etiqueta no puede estar vacía.")
        return

    notes = input("Notas opcionales: ").strip()

    print("\nPrepara el PR-03.")
    print("Dibuja SOLAMENTE el carácter o gesto indicado.")
    print("Puedes utilizar varios trazos para una misma muestra.")
    input("\nPresiona ENTER para iniciar la captura...")

    if not RECORDER.exists():
        print("No se encontró stroke_recorder.py.")
        return

    result = subprocess.run(
        [sys.executable, str(RECORDER)],
        cwd=str(BASE),
        check=False
    )

    if result.returncode != 0:
        print("El capturador terminó con un error.")
        return

    try:
        strokes = load_capture()
        features = calculate_features(strokes)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"No se pudo procesar la captura: {error}")
        return

    sample_number = len(database["samples"]) + 1

    sample = {
        "sample_id": f"S{sample_number:05d}",
        "category": CATEGORIES[category_key],
        "label": label,
        "captured_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "notes": notes,
        "features": features,
        "strokes": strokes
    }

    database["samples"].append(sample)

    temporary = DATABASE.with_suffix(".tmp")

    with temporary.open("w", encoding="utf-8") as f:
        json.dump(
            database,
            f,
            ensure_ascii=False,
            indent=2
        )

    temporary.replace(DATABASE)

    print("\nMUESTRA GUARDADA")
    print("ID:", sample["sample_id"])
    print("Categoría:", sample["category"])
    print("Etiqueta:", sample["label"])
    print("Trazos:", features["stroke_count"])
    print("Puntos:", features["point_count"])
    print("Proporción:", features["aspect_ratio"])
    print("Archivo:", DATABASE)


def feature_distance(a, b):
    keys = [
        "stroke_count",
        "aspect_ratio",
        "path_to_diagonal",
        "displacement"
    ]

    weights = {
        "stroke_count": 1.0,
        "aspect_ratio": 1.0,
        "path_to_diagonal": 1.0,
        "displacement": 0.5
    }

    total = 0.0

    for key in keys:
        av = float(a.get(key, 0))
        bv = float(b.get(key, 0))

        if key == "stroke_count":
            difference = abs(av - bv) / max(av, bv, 1)
        else:
            difference = abs(av - bv) / max(
                abs(av), abs(bv), 1
            )

        total += weights[key] * difference

    return total / sum(weights.values())


def show_samples(database):
    print("\n===== MUESTRAS REGISTRADAS =====")

    if not database["samples"]:
        print("Todavía no hay muestras.")
        return

    for sample in database["samples"]:
        f = sample["features"]

        print(
            f"{sample['sample_id']} | "
            f"{sample['category']} | "
            f"{sample['label']} | "
            f"Trazos: {f['stroke_count']} | "
            f"Puntos: {f['point_count']}"
        )

    print("\nTotal:", len(database["samples"]))


def analyze_conflicts(database):
    samples = database["samples"]

    if len(samples) < 2:
        print("Necesitas al menos dos muestras.")
        return

    print("\n===== COMPARACIÓN GEOMÉTRICA =====")

    comparisons = []

    for i in range(len(samples)):
        for j in range(i + 1, len(samples)):
            a = samples[i]
            b = samples[j]

            distance = feature_distance(
                a["features"],
                b["features"]
            )

            same_label = (
                a["category"] == b["category"]
                and a["label"] == b["label"]
            )

            comparisons.append({
                "a": a,
                "b": b,
                "distance": distance,
                "same_label": same_label
            })

    comparisons.sort(key=lambda x: x["distance"])

    for item in comparisons[:15]:
        a = item["a"]
        b = item["b"]

        relationship = (
            "MISMA ETIQUETA"
            if item["same_label"]
            else "ETIQUETAS DIFERENTES"
        )

        print(
            f"{a['label']} ({a['sample_id']}) "
            f"<-> {b['label']} ({b['sample_id']})"
        )

        print(
            f"  Distancia de características: "
            f"{item['distance']:.4f}"
        )

        print("  Tipo:", relationship)

    print(
        "\nIMPORTANTE: estas distancias son un filtro preliminar, "
        "no una medición de reconocimiento ni una prueba de colisión."
    )


def main():
    print("\n===== CODEPEN CHARACTER BENCHMARK =====")

    try:
        database = load_database()
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print("Error al cargar la base:", error)
        return

    while True:
        print("\n1. Registrar muestra")
        print("2. Ver muestras")
        print("3. Comparar características")
        print("4. Salir")

        option = input("\nSelecciona: ").strip()

        if option == "1":
            try:
                collect_sample(database)
            except (OSError, ValueError, json.JSONDecodeError) as error:
                print("Error:", error)

            database = load_database()

        elif option == "2":
            show_samples(database)

        elif option == "3":
            analyze_conflicts(database)

        elif option == "4":
            print("Benchmark finalizado.")
            break

        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()
