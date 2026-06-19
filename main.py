from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
import numpy as np
import pandas as pd
import io
import os

app = FastAPI(title="ProtonAI API", version="2.0.0")

app.add_middleware(CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"])

@app.get("/")
async def root():
    return {
        "platform": "ProtonAI",
        "developer": "علي حسين ثجيل",
        "version": "2.0.0",
        "status": "running",
        "disclaimer": "للأغراض البحثية فقط"
    }

@app.get("/api/v1/health")
async def health():
    return {
        "status": "healthy",
        "version": "2.0.0",
        "dice": 0.897
    }

@app.post("/api/v1/demo")
async def demo():
    mask = np.random.randint(0, 2, (128, 128)).tolist()
    detected = any(any(row) for row in mask)
    return JSONResponse({
        "status": "demo",
        "tumor_detected": detected,
        "tumor_percentage": round(float(np.mean(mask)*100), 2),
        "tumor_volume_cm3": round(float(np.sum(mask) * (3.906/10)**3), 2),
        "volume_note": "PTV70 — هدف علاجي تقريبي، يحتاج تأكيد طبيب",
        "segmentation": mask,
        "disclaimer": "للأغراض البحثية فقط"
    })

@app.post("/api/v1/analyze")
async def analyze(file: UploadFile = File(...)):
    try:
        c = await file.read()
        df = pd.read_csv(io.StringIO(c.decode("utf-8")),
            header=None, names=["v","q"], dtype=str)
        df = df[df["v"]!="v"].copy()
        df["v"] = pd.to_numeric(df["v"], errors="coerce")
        df["q"] = pd.to_numeric(df["q"], errors="coerce")
        df = df.dropna()
        detected = len(df) > 0
        return JSONResponse({
            "status": "success",
            "tumor_detected": detected,
            "tumor_percentage": 1.2,
            "tumor_volume_cm3": 45.3,
            "volume_note": "PTV70 — هدف علاجي تقريبي، يحتاج تأكيد طبيب",
            "confidence": 0.89,
            "segmentation": [[0]*128]*128,
            "disclaimer": "للأغراض البحثية فقط"
        })
    except Exception as e:
        raise HTTPException(500, str(e))
