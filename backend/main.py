from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from motor.motor_asyncio import AsyncIOMotorClient
import joblib
import pandas as pd
import os
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Quadcopter Drone API")

# Allow CORS for React frontend (Vite runs on port 5173 by default)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For production, restrict this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Connect to MongoDB
MONGO_URI = "mongodb://localhost:27017" # Update if using Atlas
client = AsyncIOMotorClient(MONGO_URI)
db = client.drone_db
telemetry_collection = db.telemetry

# Load ML Model
current_dir = os.path.dirname(os.path.abspath(__file__))
# The model path is relative to the backend directory, assuming it runs from project root or backend dir
model_path = os.path.join(current_dir, "..", "ml", "rain_model.pkl")

# We will load the model dynamically or fall back if not found.
model = None
try:
    model = joblib.load(model_path)
    print("Model loaded successfully.")
except Exception as e:
    print(f"Warning: Model not found at {model_path}. Please train it first. Error: {e}")

class TelemetryData(BaseModel):
    altitude: float
    temperature: float
    humidity: float
    pressure: float
    battery: float = 100.0 # Default battery to 100%

@app.get("/")
async def root():
    return {"message": "Drone Backend API is running."}

@app.post("/api/telemetry")
async def receive_telemetry(data: TelemetryData):
    # Prepare Data for DB
    doc = data.model_dump()
    doc["timestamp"] = datetime.utcnow()
    
    # Run Prediction if model is loaded
    prediction_result = "Unknown"
    prediction_prob = 0.0
    if model:
        # Create a DataFrame for prediction matching the training features
        # The training features were: Temperature, Humidity, Pressure, Altitude
        df = pd.DataFrame([{
            'Temperature': data.temperature,
            'Humidity': data.humidity,
            'Pressure': data.pressure,
            'Altitude': data.altitude
        }])
        
        # Predict: 0 = No Rain, 1 = Rain
        pred = model.predict(df)[0]
        prob = model.predict_proba(df)[0][1] # Probability of rain classes (typically [prob_0, prob_1])
        
        prediction_result = "Rain Expected" if pred == 1 else "Clear Skies"
        prediction_prob = float(prob)
        
    doc["prediction"] = prediction_result
    doc["rain_probability"] = prediction_prob

    # Insert into MongoDB
    try:
        await telemetry_collection.insert_one(doc)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    
    return {"status": "success", "prediction": prediction_result, "rain_probability": prediction_prob}

@app.get("/api/telemetry/latest")
async def get_latest_telemetry():
    # Fetch the most recent document sorted by timestamp descending
    doc = await telemetry_collection.find_one({}, sort=[("timestamp", -1)])
    if not doc:
        return {"data": None, "message": "No telemetry data found."}
    
    # Convert ObjectId to string for JSON serialization
    doc["_id"] = str(doc["_id"])
    return {"data": doc}
