
const fs = require("fs");
const vm = require("vm");
const path = require("path");

const BASE = __dirname;

const INPUT_FILE = process.argv[2]
    ? path.resolve(process.argv[2])
    : path.join(BASE, "trazos_dual.json");

const source = fs.readFileSync(
    path.join(BASE, "ndollar.js"),
    "utf8"
);

const sandbox = { console, Math, Date };

vm.createContext(sandbox);
vm.runInContext(source, sandbox);

const recognizer = new sandbox.NDollarRecognizer(false);
recognizer.Multistrokes.length = 0;

const database = JSON.parse(
    fs.readFileSync(
        path.join(BASE, "gestures.json"),
        "utf8"
    )
);

for (const gesture of database.gestures) {
    const strokes = gesture.strokes.map(stroke =>
        stroke.map(p => new sandbox.Point(p.x, p.y))
    );

    recognizer.AddGesture(
        gesture.label,
        false,
        strokes
    );
}

const capture = JSON.parse(
    fs.readFileSync(INPUT_FILE, "utf8")
);

const gestures = capture.strokes.filter(
    stroke => stroke.input_type === "gesto"
);

if (!gestures.length) {
    throw new Error("No hay gestos para reconocer.");
}

const points = gestures.map(stroke => {
    if (!stroke.points || stroke.points.length < 2) {
        throw new Error("Gesto incompleto.");
    }

    return stroke.points.map(p =>
        new sandbox.Point(
            Number(p.x),
            Number(p.y)
        )
    );
});

console.log("\n===== CODEPEN $N DUAL =====");
console.log("Gestos recibidos:", points.length);
console.log("Plantillas:", database.gestures.length);

const result = recognizer.Recognize(
    points,
    false,
    false,
    true
);

console.log("\n===== RESULTADO =====");
console.log("Candidato:", result.Name);
console.log("Puntuacion:", result.Score);
console.log("Tiempo:", result.Time, "ms");
