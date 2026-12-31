"""Is this SMS spam? API and page.   uvicorn backend.app:app"""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .words import UNKNOWN, numbers, split

ROOT = Path(__file__).resolve().parent.parent
# "async def" everywhere: requests run one after another, so the model is never loaded twice at the same time
app = FastAPI(title="SMS spam")
SHOW = [39, 6, 59, 52, 25, 71]   # test messages on the page; the fourth and the last are mistakes of the model


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


@lru_cache(maxsize=1)
def report_data():
    examples = json.loads((ROOT / "model" / "examples.json").read_text())
    return json.loads((ROOT / "model" / "report.json").read_text()) | {"examples": [examples[i] for i in SHOW]}


@lru_cache(maxsize=1)
def model():
    import onnxruntime as ort
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    session = ort.InferenceSession(str(ROOT / "model" / "model.onnx"), options, providers=["CPUExecutionProvider"])
    return session, json.loads((ROOT / "model" / "words.json").read_text())


@app.get("/api/report")
async def report():
    return report_data()


@app.post("/api/predict")
async def predict(message: Message):
    text = message.text.strip()
    if not text:
        raise HTTPException(422, "empty")
    session, vocabulary = model()
    ids = numbers(text, vocabulary)
    points = float(session.run(None, {"ids": ids})[0][0])
    # hide the words one by one: a word matters if the points fall without it
    push = []
    for i, (_, begin, end) in enumerate(split(text)):
        hidden = ids.copy()
        hidden[0, i] = UNKNOWN
        push.append({"begin": begin, "end": end, "push": points - float(session.run(None, {"ids": hidden})[0][0])})
    level = report_data()["level"]
    strong = sorted((p for p in push if p["push"] > 0.15), key=lambda p: -p["push"])[:6] if points > level else []
    return {"spam": points > level, "points": points - level, "text": text, "words": sorted(({"begin": p["begin"], "end": p["end"]} for p in strong), key=lambda p: p["begin"]),
            "chance": float(1 / (1 + np.exp(level - points)))}


app.mount("/", StaticFiles(directory=ROOT / "static", html=True))
