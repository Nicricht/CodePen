
import json
import os
import re
import subprocess
import sys
import tempfile
import time

from pathlib import Path


BASE = Path(__file__).resolve().parent

INPUT = BASE / "trazos_dual.json"
WINDOWS_INK = BASE / "test_windows_ink_dual.py"
DOLLAR_N = BASE / "test_ndollar_dual.js"

TIMEOUT = 20
RETRIES = 2


def ejecutar(comando, nombre):
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    for intento in range(1, RETRIES + 1):
        print(
            f"\n[INICIO] {nombre} | Intento {intento}",
            flush=True
        )

        inicio = time.perf_counter()

        try:
            result = subprocess.run(
                comando,
                cwd=BASE,
                capture_output=True,
                text=False,
                timeout=TIMEOUT,
                env=env
            )

        except subprocess.TimeoutExpired:
            print(
                f"[AVISO] {nombre} superó {TIMEOUT} segundos.",
                flush=True
            )

            if intento == RETRIES:
                raise RuntimeError(
                    f"{nombre} agotó los reintentos."
                )

            continue

        duration = time.perf_counter() - inicio

        stdout = (result.stdout or b"").decode(
            "utf-8", errors="replace"
        )

        stderr = (result.stderr or b"").decode(
            "utf-8", errors="replace"
        )

        print(
            f"[FINALIZADO] {nombre}: {duration:.3f} segundos",
            flush=True
        )

        if result.returncode != 0:
            raise RuntimeError(stderr or stdout)

        return stdout

    raise RuntimeError(f"No se pudo ejecutar {nombre}.")


def cargar_captura():
    if not INPUT.exists():
        raise FileNotFoundError(INPUT)

    data = json.loads(
        INPUT.read_text(encoding="utf-8")
    )

    strokes = data.get("strokes", [])

    if not strokes:
        raise ValueError("No existen trazos.")

    for index, stroke in enumerate(strokes, 1):
        kind = stroke.get("input_type")

        if kind not in ("texto", "gesto"):
            raise ValueError(
                f"Tipo inválido en trazo {index}: {kind}"
            )

        if len(stroke.get("points", [])) < 2:
            raise ValueError(
                f"Trazo {index} incompleto."
            )

    return data, strokes


def agrupar_trazos(strokes):
    groups = []
    current_type = None
    current_strokes = []

    for stroke in strokes:
        kind = stroke["input_type"]

        if current_type is not None and kind != current_type:
            groups.append({
                "type": current_type,
                "strokes": current_strokes
            })

            current_strokes = []

        current_type = kind
        current_strokes.append(stroke)

    if current_strokes:
        groups.append({
            "type": current_type,
            "strokes": current_strokes
        })

    return groups


def crear_archivo_temporal(original, strokes, folder):
    document = dict(original)

    document["strokes"] = strokes
    document["stroke_count"] = len(strokes)

    path = Path(folder) / f"grupo_{len(list(Path(folder).glob('*.json')))}.json"

    path.write_text(
        json.dumps(document, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    return path


def reconocer_texto(capture_path):
    output = ejecutar(
        [
            sys.executable,
            str(WINDOWS_INK),
            str(capture_path)
        ],
        "WINDOWS INK"
    )

    print(output)

    results = re.findall(
        r"Resultado \d+:\s*\n((?:\d+\.\s*.+\n?)+)",
        output
    )

    if not results:
        raise RuntimeError(
            "Windows Ink no devolvió candidatos."
        )

    candidates = re.findall(
        r"^\d+\.\s*(.+)$",
        results[0],
        re.MULTILINE
    )

    if not candidates:
        raise RuntimeError("Candidatos vacíos.")

    return candidates[0].strip()


def reconocer_gesto(capture_path):
    output = ejecutar(
        [
            "node",
            str(DOLLAR_N),
            str(capture_path)
        ],
        "RECONOCEDOR $N"
    )

    print(output)

    match = re.search(
        r"Candidato:\s*(.+)",
        output
    )

    if not match:
        raise RuntimeError("$N no devolvió candidato.")

    return match.group(1).strip()


def convertir_gesto(gesture):
    commands = {
        "ESPACIO": " ",
        "ENTER": "\n",
        "TAB": "\t",
        "BACKSPACE": "[BACKSPACE]"
    }

    return commands.get(
        gesture,
        f"[{gesture}]"
    )


def main():
    print("\n===== CODEPEN INPUT ENGINE =====")

    original, strokes = cargar_captura()
    groups = agrupar_trazos(strokes)

    print("Trazos totales:", len(strokes))
    print("Grupos detectados:", len(groups))

    sequence = []

    with tempfile.TemporaryDirectory(
        prefix="codepen_"
    ) as folder:

        for index, group in enumerate(groups, 1):
            kind = group["type"]
            group_strokes = group["strokes"]

            capture_path = crear_archivo_temporal(
                original,
                group_strokes,
                folder
            )

            print(
                f"\n===== GRUPO {index} ====="
            )

            print("Tipo:", kind)
            print("Trazos:", len(group_strokes))

            if kind == "texto":
                result = reconocer_texto(capture_path)
                sequence.append(result)

                print("Texto reconocido:", result)

            elif kind == "gesto":
                result = reconocer_gesto(capture_path)
                sequence.append(convertir_gesto(result))

                print("Gesto reconocido:", result)

    final_text = "".join(sequence)

    print("\n===== SECUENCIA RESULTANTE =====")
    print(repr(final_text))

    print("\nProcesamiento finalizado.")


if __name__ == "__main__":
    try:
        main()

    except Exception as error:
        print(
            "\nERROR:",
            type(error).__name__,
            str(error),
            flush=True
        )
        sys.exit(1)
