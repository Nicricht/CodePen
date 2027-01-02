
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "trazos.json"
OUTPUT = BASE / "visualizador.html"

data = json.loads(SOURCE.read_text(encoding="utf-8"))
strokes = data["strokes"]

points = [
    p for s in strokes for p in s["points"]
]

if not points:
    raise SystemExit("No hay puntos registrados.")

WIDTH, HEIGHT, MARGIN = 1000, 650, 65

min_x = min(p["x"] for p in points)
max_x = max(p["x"] for p in points)
min_y = min(p["y"] for p in points)
max_y = max(p["y"] for p in points)

range_x = max(max_x - min_x, 1)
range_y = max(max_y - min_y, 1)

scale = min(
    (WIDTH - 2 * MARGIN) / range_x,
    (HEIGHT - 2 * MARGIN) / range_y
)

offset_x = (WIDTH - range_x * scale) / 2
offset_y = (HEIGHT - range_y * scale) / 2

colors = [
    "#2563eb", "#16a34a", "#dc2626",
    "#9333ea", "#ea580c", "#0891b2",
    "#be185d", "#475569"
]

elements = []

for i, stroke in enumerate(strokes):

    pts = stroke["points"]

    if not pts:
        continue

    coordinates = [
        (
            offset_x + (p["x"] - min_x) * scale,
            offset_y + (p["y"] - min_y) * scale
        )
        for p in pts
    ]

    color = colors[i % len(colors)]

    line = " ".join(
        f"{x:.2f},{y:.2f}" for x, y in coordinates
    )

    sx, sy = coordinates[0]
    ex, ey = coordinates[-1]

    elements.append(f"""
    <polyline points="{line}"
        fill="none" stroke="{color}"
        stroke-width="4"
        stroke-linecap="round"
        stroke-linejoin="round"/>

    <circle cx="{sx}" cy="{sy}" r="7" fill="{color}"/>
    <circle cx="{ex}" cy="{ey}" r="5"
        fill="white" stroke="{color}" stroke-width="3"/>

    <text x="{sx + 10}" y="{sy - 10}"
        fill="{color}" font-size="17">{i + 1}</text>
    """)

page = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>CodePen - Reconstrucción global</title>
<style>
body {{
    font-family: Arial;
    background: #f1f5f9;
    padding: 20px;
}}
main {{
    background: white;
    border-radius: 12px;
    padding: 15px;
    overflow: auto;
}}
svg {{
    width: 100%;
    min-width: 600px;
}}
</style>
</head>
<body>
<h1>CodePen: reconstrucción global</h1>
<p>Trazos: {len(strokes)} | Puntos: {len(points)}</p>
<main>
<svg viewBox="0 0 {WIDTH} {HEIGHT}"
     xmlns="http://www.w3.org/2000/svg">
<rect width="100%" height="100%" fill="white"/>
<defs>
<pattern id="grid" width="25" height="25"
         patternUnits="userSpaceOnUse">
<path d="M25 0 L0 0 0 25"
      fill="none" stroke="#e2e8f0"/>
</pattern>
</defs>
<rect width="100%" height="100%" fill="url(#grid)"/>
{''.join(elements)}
</svg>
</main>
<p>Los números indican el orden de los trazos.
Los círculos indican inicio y final.</p>
</body>
</html>
"""

OUTPUT.write_text(page, encoding="utf-8")

print("Visualizador global generado.")
print("Trazos:", len(strokes))
print("Puntos:", len(points))
print("Archivo:", OUTPUT)
