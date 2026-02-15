from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import tensorflow as tf
import numpy as np
from PIL import Image
import io
import requests
import os

# -----------------------
# APP INITIALIZATION
# -----------------------
app = FastAPI(
    title="AgroPredict API",
    description="Crop Disease Detection, Weather Info & Agro Assistant",
    version="1.0.0"
)

# -----------------------
# CORS
# -----------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------
# ROOT ROUTE (TEST)
# -----------------------
@app.get("/")
def root():
    return {"status": "AgroPredict backend running"}

# -----------------------
# MODEL LOADING (SAFE)
# -----------------------
MODEL_PATH = "model/plant_disease_model.keras"
model = None

@app.on_event("startup")
def load_model_on_startup():
    global model
    if os.path.exists(MODEL_PATH):
        try:
            model = tf.keras.models.load_model(MODEL_PATH, compile=False)
            print(f"✅ Model loaded successfully from {MODEL_PATH}")
        except Exception as e:
            print("❌ Error loading model:", e)
            model = None
    else:
        print(f"❌ Model file not found at {MODEL_PATH}")

# -----------------------
# CLASS LABELS
# -----------------------
CLASS_NAMES = [
    "Pepper__bell___Bacterial_spot",
    "Pepper__bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Tomato_Bacterial_spot",
    "Tomato_Early_blight",
    "Tomato_Late_blight",
    "Tomato_Leaf_Mold",
    "Tomato_Septoria_leaf_spot",
    "Tomato_Spider_mites_Two_spotted_spider_mite",
    "Tomato__Target_Spot",
    "Tomato__Tomato_YellowLeaf__Curl_Virus",
    "Tomato__mosaic_virus",
    "Tomato_healthy",
]

# -----------------------
# WEATHER API
# -----------------------
@app.get("/weather")
def get_weather():
    API_KEY = "0dd4d42ed4babca384dca717ccbc1767"
    lat, lon = 11.1271, 78.6569

    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
    )

    try:
        r = requests.get(url, timeout=5).json()
        return {
            "temperature": r["main"]["temp"],
            "humidity": r["main"]["humidity"],
            "rainfall_1h": r.get("rain", {}).get("1h", 0),
            "wind_speed": r["wind"]["speed"],
            "last_updated": r["dt"]
        }
    except Exception as e:
        return {"error": str(e)}

# -----------------------
# DISEASE PREDICTION
# -----------------------
@app.post("/predict")
async def predict_disease(file: UploadFile = File(...)):
    if model is None:
        return {"error": "Model not loaded. Please restart server."}

    try:
        img_bytes = await file.read()
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")

        # ✅ MATCH MODEL INPUT SHAPE
        img = img.resize((128, 128))

        img_array = np.array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)

        prediction = model.predict(img_array)
        idx = int(np.argmax(prediction))
        confidence = float(np.max(prediction))

        disease = CLASS_NAMES[idx]

        if confidence > 0.60:
            disease = "Uncertain – Please upload a clearer leaf image"

        return {
            "disease": disease,
            "confidence": round(confidence, 2),
            "preventions": get_prevention_tips(disease)
        }

    except Exception as e:
        return {"error": f"Prediction failed: {str(e)}"}

# -----------------------
# PREVENTION TIPS
# -----------------------
def get_prevention_tips(disease):
    tips = {
        "Tomato_Early_blight": [
            "Remove infected leaves",
            "Improve air circulation",
            "Apply copper fungicide"
        ],
        "Tomato_Late_blight": [
            "Use resistant varieties",
            "Avoid overhead watering",
            "Apply fungicide"
        ],
        "Tomato_Bacterial_spot": [
            "Use certified seeds",
            "Avoid working on wet plants"
        ],
        "Potato___Early_blight": [
            "Crop rotation",
            "Adequate plant spacing",
            "Use Chlorothalonil spray"
        ],
        "Potato___Late_blight": [
            "Destroy infected plants",
            "Avoid humidity",
            "Apply Mancozeb fungicide"
        ],
        "Tomato_healthy": [
            "Plant is healthy",
            "Continue regular watering & fertilizing"
        ],
    }
    return tips.get(
        disease,
        ["Maintain proper watering", "Remove infected parts", "Use organic fungicide"]
    )

# -----------------------
# CHATBOT
# -----------------------
class ChatRequest(BaseModel):
    message: str
def agro_ai_reply(user_text: str) -> str:
    text = user_text.lower()

    # ----------------------------------
    # Greetings
    # ----------------------------------
    if any(word in text for word in ["hi", "hello", "hey", "good morning", "good evening"]):
        return (
            "Hello 👋 I’m your Agro Assistant 🌾\n"
            "I can help you with crops, soil, irrigation, fertilizers, pests, diseases, "
            "weather, harvesting, storage, and government schemes."
        )
    if any(word in text for word in ["measure","measurement","ratio"]):
        return (
             "Soil mixture for plant:\n"
             "• 1 part garden soil\n"
             "• 1 part compost\n"
             "• 1 part sand (for good drainage)"
        )


    # ----------------------------------
    # Tulsi (Holy Basil) Plant – Step by Step
    # ----------------------------------
    if any(word in text for word in [
        "tulsi", 
        "tulsi plant", 
        "holy basil", 
        "how to grow ", 
        "steps to grow plant"
        "step by step to grow plant"
    ]):
        return (
            "🌿 Plant Growing Steps:\n"
            "1️⃣ Choose healthy  seeds or sapling\n"
            "2️⃣ Select a pot with drainage or garden soil\n"
            "3️⃣ Prepare soil (soil + compost + sand)\n"
            "4️⃣ Sow seeds lightly or plant sapling\n"
            "5️⃣ Water regularly (do not overwater)\n"
            "6️⃣ Provide 4–6 hours of sunlight\n"
            "7️⃣ Remove dry leaves and pinch flowers\n"
            "8️⃣ Harvest leaves gently when mature"
        )

    # ----------------------------------
    # Plant / Crop Care
    # ----------------------------------
    if any(word in text for word in ["plant care", "crop care", "plant growth"]):
        return (
            "🌱 Crop Care Guidelines:\n"
            "• Choose healthy seeds\n"
            "• Fertile soil with good drainage\n"
            "• Proper sunlight (6–8 hours)\n"
            "• Timely watering\n"
            "• Weed control\n"
            "• Pest & disease monitoring"
        )

    # ----------------------------------
    # Soil Management
    # ----------------------------------
    if any(word in text for word in ["soil", "soil type", "soil fertility", "soil health"]):
        return (
            "🌍 Soil Management:\n"
            "• Loamy soil is best for most crops\n"
            "• Add compost or organic manure\n"
            "• Test soil pH regularly\n"
            "• Avoid soil erosion\n"
            "• Practice crop rotation"
        )

    # ----------------------------------
    # Seed Selection
    # ----------------------------------
    if any(word in text for word in ["seed", "seed selection", "best seeds"]):
        return (
            "🌾 Seed Selection Tips:\n"
            "• Use certified seeds\n"
            "• Choose climate-suitable varieties\n"
            "• Disease-resistant seeds are better\n"
            "• Avoid old or damaged seeds"
        )

    # ----------------------------------
    # Sowing / Planting
    # ----------------------------------
    if any(word in text for word in ["sowing", "planting", "seed planting"]):
        return (
            "🚜 Sowing Methods:\n"
            "• Line sowing for uniform growth\n"
            "• Proper depth is important\n"
            "• Maintain correct spacing\n"
            "• Avoid overcrowding plants"
        )

    # ----------------------------------
    # Irrigation / Watering
    # ----------------------------------
    if any(word in text for word in ["watering", "water", "irrigation"]):
        return (
            "💧 Irrigation Tips:\n"
            "• Water early morning or evening\n"
            "• Drip irrigation saves water\n"
            "• Avoid over-irrigation\n"
            "• Ensure proper drainage"
        )

    # ----------------------------------
    # Fertilizers & Nutrients
    # ----------------------------------
    if any(word in text for word in ["fertilizer", "manure", "nutrients", "npk"]):
        return (
            "🧪 Fertilizer Management:\n"
            "• Nitrogen (N) – leaf growth\n"
            "• Phosphorus (P) – root strength\n"
            "• Potassium (K) – flowering & fruits\n"
            "• Use compost & FYM for soil health"
        )

    # ----------------------------------
    # Organic Farming
    # ----------------------------------
    if any(word in text for word in ["organic", "organic farming", "natural farming"]):
        return (
            "🌿 Organic Farming:\n"
            "• Use compost & vermicompost\n"
            "• Neem oil for pest control\n"
            "• Avoid chemical fertilizers\n"
            "• Improves soil health long-term"
        )

    # ----------------------------------
    # Pests
    # ----------------------------------
    if any(word in text for word in ["pest", "insect", "worm", "bug"]):
        return (
            "🐛 Pest Control:\n"
            "• Use neem oil spray weekly\n"
            "• Remove infected plants\n"
            "• Encourage natural predators\n"
            "• Avoid excessive chemicals"
        )

    # ----------------------------------
    # Crop Diseases
    # ----------------------------------
    if any(word in text for word in ["disease", "leaf spot", "fungal", "blight"]):
        return (
            "🦠 Disease Management:\n"
            "• Remove infected leaves\n"
            "• Maintain field hygiene\n"
            "• Use organic fungicides\n"
            "• Avoid water stagnation"
        )

    # ----------------------------------
    # Tomato Specific
    # ----------------------------------
    if "tomato" in text:
        return (
            "🍅 Tomato Cultivation:\n"
            "• Needs full sunlight\n"
            "• Well-drained soil\n"
            "• Regular watering\n"
            "• Yellow leaves = nutrient deficiency or overwatering"
        )

    # ----------------------------------
    # Weather & Climate
    # ----------------------------------
    if any(word in text for word in ["rain", "heat", "weather", "temperature"]):
        return (
            "☀️ Weather Advisory:\n"
            "• Protect crops during heavy rain\n"
            "• Provide shade during heat waves\n"
            "• Mulching helps retain moisture"
        )

    # ----------------------------------
    # Drought Management
    # ----------------------------------
    if any(word in text for word in ["drought", "water shortage"]):
        return (
            "🌵 Drought Management:\n"
            "• Rainwater harvesting\n"
            "• Drip irrigation\n"
            "• Drought-resistant crops\n"
            "• Mulching to conserve moisture"
        )

    # ----------------------------------
    # Flood Management
    # ----------------------------------
    if any(word in text for word in ["flood", "waterlogging"]):
        return (
            "🌊 Flood Management:\n"
            "• Improve drainage\n"
            "• Raised bed farming\n"
            "• Avoid sowing before heavy rain\n"
            "• Remove damaged plants"
        )

    # ----------------------------------
    # Harvesting
    # ----------------------------------
    if any(word in text for word in ["harvest", "harvesting"]):
        return (
            "🌾 Harvesting Tips:\n"
            "• Harvest at proper maturity\n"
            "• Avoid harvesting in rain\n"
            "• Use clean tools\n"
            "• Handle crops carefully"
        )

    # ----------------------------------
    # Storage
    # ----------------------------------
    if any(word in text for word in ["storage", "store crops"]):
        return (
            "🏪 Crop Storage:\n"
            "• Dry crops before storage\n"
            "• Use ventilated storage\n"
            "• Protect from pests\n"
            "• Maintain low moisture"
        )

    # ----------------------------------
    # Farm Machinery
    # ----------------------------------
    if any(word in text for word in ["machinery", "tractor", "tools"]):
        return (
            "🚜 Farm Machinery:\n"
            "• Tractors reduce labor\n"
            "• Seed drills ensure uniform sowing\n"
            "• Sprayers for pest control\n"
            "• Proper maintenance increases life"
        )

    # ----------------------------------
    # Government Schemes
    # ----------------------------------
    if any(word in text for word in ["scheme", "subsidy", "government"]):
        return (
            "🏛️ Government Schemes:\n"
            "• PM-KISAN\n"
            "• Crop insurance (PMFBY)\n"
            "• Soil Health Card\n"
            "• Subsidies for irrigation & machinery"
        )

    # ----------------------------------
    # Default Response
    # ----------------------------------
    return (
        "🌱 I can assist you with:\n"
        "• Crop cultivation\n"
        "• Soil & irrigation\n"
        "• Fertilizers\n"
        "• Pest & disease control\n"
        "• Weather & disaster management\n"
        "Please ask your agriculture-related question clearly."
    )


@app.post("/chat")
async def chat(req: ChatRequest):
    return {"reply": agro_ai_reply(req.message)}

# -----------------------
# RUN APP
# -----------------------
if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
