from flask import Flask, request, jsonify
from flask_cors import CORS
from tensorflow.keras.models import load_model
import numpy as np
from PIL import Image
import io

app = Flask(__name__)
CORS(app)   # 🔥 Important (allows frontend to connect)

# Load model
model = load_model("models/efficientnet_wheat.h5")

# ⚠️ Update according to your dataset
class_names = ["Healthy", "Leaf Rust", "Powdery Mildew", "Yellow Rust", "Septoria"]

def preprocess(img):
    img = img.resize((224, 224))
    img = np.array(img) / 255.0
    img = np.expand_dims(img, axis=0)
    return img

@app.route("/predict", methods=["POST"])
def predict():
    file = request.files['file']
    img = Image.open(io.BytesIO(file.read())).convert("RGB")

    img = preprocess(img)

    prediction = model.predict(img)
    index = np.argmax(prediction)

    return jsonify({
        "prediction": class_names[index],
        "confidence": float(np.max(prediction)) * 100
    })

if __name__ == "__main__":
    app.run(debug=True)