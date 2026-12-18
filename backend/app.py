

from flask import Flask, request, jsonify
from flask_cors import CORS
from pathlib import Path
import numpy as np
from PIL import Image
import io
import os
import threading

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "efficientnet_wheat.h5"

model = None
model_error = None
model_lock = threading.Lock()

class_names = [
    "Healthy",
    "Leaf Rust",
    "Powdery Mildew",
    "Yellow Rust",
    "Septoria"
]


def load_model_background():
    global model, model_error

    try:
        print("Loading TensorFlow model in background...", flush=True)

        from tensorflow.keras.models import load_model

        loaded_model = load_model(str(MODEL_PATH), compile=False)

        with model_lock:
            model = loaded_model
            model_error = None

        print("Wheat disease model loaded successfully!", flush=True)

    except Exception as e:
        model_error = str(e)
        print(f"Model loading failed: {e}", flush=True)


def preprocess(img):
    img = img.resize((224, 224))
    img = np.array(img) / 255.0
    img = np.expand_dims(img, axis=0)
    return img


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "Wheat Disease Detection API is running"
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "model_loaded": model is not None,
        "model_error": model_error
    })


@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"error": "Please upload an image"}), 400

    if model is None:
        return jsonify({
            "error": "Disease detection model is still loading. Please try again.",
            "model_error": model_error
        }), 503

    file = request.files["file"]

    try:
        img = Image.open(
            io.BytesIO(file.read())
        ).convert("RGB")

        img = preprocess(img)

        prediction = model.predict(img)

        index = int(np.argmax(prediction))

        return jsonify({
            "prediction": class_names[index],
            "confidence": float(np.max(prediction)) * 100
        })

    except Exception as e:
        print(f"Prediction error: {e}", flush=True)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))

    # Start model loading separately from Flask startup.
    threading.Thread(
        target=load_model_background,
        daemon=True
    ).start()

    print(f"Starting Flask server on port {port}", flush=True)

    app.run(
        host="0.0.0.0",
        port=port,
        threaded=True,
        use_reloader=False
    )
