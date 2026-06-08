from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import pandas as pd
from pathlib import Path

app = FastAPI(title="Airbnb Segment API", description="Tahmin servisi API arayüzü")

# Yollar /models/ dizinini işaret eder
MODEL_PATH = Path("../models/best_model.joblib")
PIPELINE_PATH = Path("../models/pipeline.joblib")

pipeline = None
model = None

@app.on_event("startup")
def load_models():
    global pipeline, model
    # Not: models/*.joblib dosyalarının var olduğundan emin olunmalı
    if PIPELINE_PATH.exists() and MODEL_PATH.exists():
        pipeline = joblib.load(PIPELINE_PATH)
        model = joblib.load(MODEL_PATH)
    else:
        print("Uyarı: Model veya pipeline bulunamadı. Lütfen önce modeli eğitin ve kaydedin.")

class ListingFeatures(BaseModel):
    latitude: float
    longitude: float
    price: float
    minimum_nights: int
    number_of_reviews: int
    reviews_per_month: float

@app.post("/predict")
def predict_segment(features: ListingFeatures):
    if pipeline is None or model is None:
        return {"error": "Modeller yüklenemedi. Sunucu başlatılırken hata oluştu."}
    
    # Gelen veriyi DataFrame'e çevir
    df = pd.DataFrame([features.dict()])
    
    # Pipepine ile dönüştür
    transformed = pipeline.transform(df)
    
    # Tahmin yap
    cluster_id = int(model.predict(transformed)[0])
    
    return {"cluster_id": cluster_id, "status": "success"}

# Uvicorn ile çalıştırmak için:
# uvicorn app.api:app --reload
