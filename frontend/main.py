
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
from PIL import Image
import io
from tensorflow.keras.models import load_model

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Load model
model = load_model("D:/WheatLeafDisease/v0-wheat-disease-dashboard/final_mobilenet_model.keras")

# ✅ Class names (adjust if needed)
class_names = ['aphid_test',
    'black_rust_test',
    'blast_test',
    'brown_rust_test',
    'common_root_rot_test',
    'fusarium_head_blight',
    'healthy_test',
    'leaf_blight_test',
    'mildew_test',
    'mite_test',
    'septoria_test',
    'smut_test',
    'stem_fly_test',
    'tan_spot_test',
    'yellow_rust_test']

# ✅ Preprocessing
def preprocess_image(image: Image.Image):
    image = image.resize((224, 224))
    image = np.array(image) / 255.0
    image = np.expand_dims(image, axis=0)
    return image

# ✅ Prediction API
@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")

        processed_image = preprocess_image(image)

        prediction = model.predict(processed_image)
        predicted_class = class_names[np.argmax(prediction)]
        confidence = float(np.max(prediction))

        return {
            "prediction": predicted_class,
            "confidence": confidence
        }

    except Exception as e:
        return {"error": str(e)}