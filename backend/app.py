
from flask import Flask, request, jsonify
from flask_cors import CORS
from tensorflow.keras.models import load_model
from pathlib import Path
import numpy as np
from PIL import Image
import io
import os

app = Flask(__name__)
CORS(app)

# Load model using an absolute path
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "efficientnet_wheat.h5"

model = load_model(str(MODEL_PATH), compile=False)

class_names = [
    "Healthy",
    "Leaf Rust",
    "Powdery Mildew",
    "Yellow Rust",
    "Septoria"
]

def preprocess(img):
    img = img.resize((224, 224))
    img = np.array(img) / 255.0
    img = np.expand_dims(img, axis=0)
    return img

@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "Wheat Disease Detection API is running"})

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"})

@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"error": "Please upload an image"}), 400

    file = request.files["file"]

    try:
        img = Image.open(io.BytesIO(file.read())).convert("RGB")
        img = preprocess(img)

        prediction = model.predict(img)
        index = int(np.argmax(prediction))

        return jsonify({
            "prediction": class_names[index],
            "confidence": float(np.max(prediction)) * 100
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
