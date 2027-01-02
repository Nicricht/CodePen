
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const BASE = __dirname;
const LIBRARY = path.join(BASE, "ndollar.js");
const CAPTURE = path.join(BASE, "trazos.json");
const DATABASE = path.join(BASE, "gestures.json");

function loadRecognizer() {
    const source = fs.readFileSync(LIBRARY, "utf8");
    const sandbox = { console, Math, Date };

    vm.createContext(sandbox);
    vm.runInContext(source, sandbox);

    const recognizer = new sandbox.NDollarRecognizer(false);

    // Eliminar las 16 plantillas de demostración.
    recognizer.Multistrokes.length = 0;

    return { recognizer, Point: sandbox.Point };
}

function loadCapture(Point) {
    const data = JSON.parse(
        fs.readFileSync(CAPTURE, "utf8")
    );

    if (!Array.isArray(data.strokes) || !data.strokes.length) {
        throw new Error("No existen trazos para procesar.");
    }

    if (data.strokes.length > 5) {
        throw new Error(
            "Demasiados trazos. $N puede generar muchas permutaciones."
        );
    }

    return data.strokes.map(stroke => {
        if (!Array.isArray(stroke.points) || stroke.points.length < 2) {
            throw new Error("Se encontró un trazo incompleto.");
        }

        return stroke.points.map(p => {
            const x = Number(p.x);
            const y = Number(p.y);

            if (!Number.isFinite(x) || !Number.isFinite(y)) {
                throw new Error("Coordenadas inválidas.");
            }

            return new Point(x, y);
        });
    });
}

function loadDatabase() {
    if (!fs.existsSync(DATABASE)) {
        return { version: 1, gestures: [] };
    }

    return JSON.parse(fs.readFileSync(DATABASE, "utf8"));
}

function saveDatabase(database) {
    const temp = DATABASE + ".tmp";

    fs.writeFileSync(
        temp,
        JSON.stringify(database, null, 2),
        "utf8"
    );

    fs.renameSync(temp, DATABASE);
}

function registerGesture(label) {
    if (!label) {
        throw new Error("Debes indicar una etiqueta.");
    }

    const { Point } = loadRecognizer();
    const strokes = loadCapture(Point);
    const database = loadDatabase();

    database.gestures.push({
        label: label.toUpperCase(),
        strokes: strokes.map(stroke =>
            stroke.map(p => ({ x: p.X, y: p.Y }))
        )
    });

    saveDatabase(database);

    console.log("\n===== GESTO REGISTRADO =====");
    console.log("Etiqueta:", label.toUpperCase());
    console.log("Trazos:", strokes.length);
    console.log("Archivo:", DATABASE);
    console.log("Total de plantillas:", database.gestures.length);
}

function recognizeGesture() {
    const { recognizer, Point } = loadRecognizer();
    const database = loadDatabase();

    if (!database.gestures.length) {
        throw new Error("Primero debes registrar una plantilla.");
    }

    // Cargar exclusivamente nuestras plantillas.
    for (const gesture of database.gestures) {
        const strokes = gesture.strokes.map(stroke =>
            stroke.map(p => new Point(p.x, p.y))
        );

        recognizer.AddGesture(
            gesture.label,
            false,
            strokes
        );
    }

    // Captura nueva del PR-03.
    const input = loadCapture(Point);

    const result = recognizer.Recognize(
        input,
        false,
        false,
        true
    );

    console.log("\n===== CODEPEN GESTURE RESULT =====");
    console.log("Candidato:", result.Name);
    console.log("Confianza:", result.Score.toFixed(4));
    console.log("Tiempo:", result.Time, "ms");

    console.log("\nPlantillas utilizadas:", database.gestures.length);

    if (result.Name === "No match.") {
        console.log("No se reconoció ningún gesto.");
    }
}

try {
    const action = process.argv[2];

    if (action === "registrar") {
        registerGesture(process.argv[3]);
    } else if (action === "reconocer") {
        recognizeGesture();
    } else {
        console.log("Uso:");
        console.log("node codepen_gestures.js registrar ESPACIO");
        console.log("node codepen_gestures.js reconocer");
    }
} catch (error) {
    console.error("\nERROR:", error.message);
    process.exitCode = 1;
}
