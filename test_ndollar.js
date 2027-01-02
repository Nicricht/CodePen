
const fs = require("fs");
const vm = require("vm");
const path = require("path");

const source = fs.readFileSync(
    path.join(__dirname, "ndollar.js"),
    "utf8"
);

const sandbox = { console, Math, Date };

vm.createContext(sandbox);
vm.runInContext(source, sandbox);

const recognizer = new sandbox.NDollarRecognizer(false);

const file = path.join(__dirname, "trazos.json");
const data = JSON.parse(
    fs.readFileSync(file, "utf8")
);

if (!Array.isArray(data.strokes) || data.strokes.length === 0) {
    throw new Error("No hay trazos disponibles.");
}

const strokes = data.strokes.map(stroke => {
    if (!Array.isArray(stroke.points) || !stroke.points.length) {
        throw new Error("Se encontró un trazo vacío.");
    }

    return stroke.points.map(point =>
        new sandbox.Point(
            Number(point.x),
            Number(point.y)
        )
    );
});

console.log("\n===== CODEPEN $N REAL INPUT =====");
console.log("Archivo: trazos.json");
console.log("Trazos:", strokes.length);
console.log(
    "Puntos:",
    strokes.reduce((sum, stroke) => sum + stroke.length, 0)
);

const result = recognizer.Recognize(
    strokes,
    false,
    false,
    true
);

console.log("\n===== RESULTADO =====");
console.log("Candidato:", result.Name);
console.log("Confianza:", result.Score);
console.log("Tiempo:", result.Time, "ms");

console.log("\nPrueba finalizada.");
