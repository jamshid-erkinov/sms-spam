"""Train the SMS spam filter: a small GRU that reads a message word by word.

    python train/train.py          # downloads the messages (200 KB), trains in a few minutes on a CPU, writes model/

Data: SMS Spam Collection (Almeida and Gomez Hidalgo, 2011), UCI, CC BY 4.0. Repeated messages are removed before the split,
otherwise the same spam would stand both in training and in the test.
"""
import json
import re
import sys
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend.words import numbers, split  # noqa: E402

URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"
RAW, MODEL = ROOT / "data" / "raw", ROOT / "model"


def data():
    """Training, validation and test messages; the share of spam is the same in each."""
    path = RAW / "sms.zip"
    if not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL, path)
    with zipfile.ZipFile(path) as z:
        rows = [line.split("\t", 1) for line in z.read("SMSSpamCollection").decode("utf8").strip().split("\n")]
    d = pd.DataFrame(rows, columns=["kind", "text"])
    d["spam"] = (d.kind == "spam").astype(int)
    d["key"] = d.text.str.lower().str.replace(r"\d", "0", regex=True).str.replace(r"\W+", " ", regex=True).str.strip()
    d = d.drop_duplicates("key")[["text", "spam"]].reset_index(drop=True)
    rest, test = train_test_split(d, test_size=0.25, random_state=42, stratify=d.spam)
    train, val = train_test_split(rest, test_size=0.15, random_state=42, stratify=rest.spam)
    return train, val, test


def rule(text):
    """What a person would do in five minutes: a bait word together with a long number."""
    return int(bool(re.search(r"free|win|won|prize|claim|cash|urgent|txt|reply|call", text.lower()) and re.search(r"\d{4,}", text)))


class Net(torch.nn.Module):
    def __init__(self, words, size=48):
        super().__init__()
        self.words = torch.nn.Embedding(words, 32, padding_idx=0)
        self.drop = torch.nn.Dropout(0.4)
        self.gru = torch.nn.GRU(32, size, batch_first=True, bidirectional=True)
        self.out = torch.nn.Linear(2 * size, 1)

    def forward(self, ids):
        h, _ = self.gru(self.drop(self.words(ids)))
        h = h.masked_fill((ids == 0)[..., None], -1e9).amax(1)   # the strongest signal anywhere in the message
        return self.out(self.drop(h))[:, 0]


def vocabulary(texts):
    count = Counter(w for t in texts for w, _, _ in split(t))
    return {w: i + 2 for i, (w, n) in enumerate(count.most_common()) if n >= 2}


def table(texts, words):
    rows = [numbers(t, words)[0] for t in texts]
    out = np.zeros((len(rows), max(map(len, rows))), np.int64)
    for i, r in enumerate(rows):
        out[i, :len(r)] = r
    return torch.tensor(out)


def fit(train, val, words, seed=42, epochs=14):
    torch.manual_seed(seed)
    net = Net(len(words) + 2)
    opt = torch.optim.AdamW(net.parameters(), lr=3e-3, weight_decay=0.01)
    loss_fn = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(3.0))
    X, y = table(train.text, words), torch.tensor(train.spam.to_numpy(), dtype=torch.float32)
    V, v = table(val.text, words), torch.tensor(val.spam.to_numpy(), dtype=torch.float32)
    best, keep = 1e9, None
    for epoch in range(epochs):
        net.train()
        for pick in torch.randperm(len(X)).split(64):
            ids = X[pick]
            ids = torch.where((torch.rand(ids.shape) < 0.05) & (ids > 0), 1, ids)   # sometimes hide a word, so that new words do not surprise it
            loss = loss_fn(net(ids), y[pick])
            opt.zero_grad()
            loss.backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            now = float(loss_fn(net(V), v))
        if now < best:
            best, keep = now, {k: w.clone() for k, w in net.state_dict().items()}
    net.load_state_dict(keep)
    return net.eval()


def border(spam, points, false=0.005):
    """The level at which at most 0.5% of the ordinary validation messages go to spam."""
    ordinary = np.sort(points[spam == 0])[::-1]
    return float(max(ordinary[int(len(ordinary) * false)], np.sort(points[spam == 1])[0])) + 1e-6


def measure(spam, said):
    spam, said = np.asarray(spam), np.asarray(said).astype(int)
    hit = int((said & spam).sum())
    return {"caught": 100 * hit / int(spam.sum()), "false": 100 * int((said & (1 - spam)).sum()) / int((1 - spam).sum()),
            "f1": 200 * hit / int(said.sum() + spam.sum())}


def bayes(train, test):
    count = CountVectorizer(ngram_range=(1, 2), min_df=2).fit(train.text)
    return MultinomialNB(alpha=0.1).fit(count.transform(train.text), train.spam).predict(count.transform(test.text))


def export(net):
    torch.onnx.export(net, torch.ones(1, 5, dtype=torch.int64), str(MODEL / "model.onnx"), input_names=["ids"], output_names=["points"],
                      dynamic_axes={"ids": {0: "b", 1: "n"}, "points": {0: "b"}}, opset_version=17, dynamo=False)


def run_app_model(texts, words):
    import onnxruntime as ort
    session = ort.InferenceSession(str(MODEL / "model.onnx"), providers=["CPUExecutionProvider"])
    return np.array([float(session.run(None, {"ids": numbers(t, words)})[0][0]) for t in texts])


def main():
    train, val, test = data()
    words = vocabulary(train.text)
    net = fit(train, val, words)
    MODEL.mkdir(exist_ok=True)
    export(net)
    level = border(val.spam.to_numpy(), run_app_model(val.text, words))
    points = run_app_model(test.text, words)
    said = points > level
    facts = {"train": len(train) + len(val), "test": len(test), "test_spam": int(test.spam.sum()), "test_good": int((1 - test.spam).sum()), "words": len(words),
             "kb": (MODEL / "model.onnx").stat().st_size / 1e3, **measure(test.spam, said), "missed": int(((1 - said) * test.spam).sum()),
             "wrong": int((said * (1 - test.spam)).sum()), **{"base_" + k: v for k, v in measure(test.spam, test.text.map(rule)).items()},
             **{"bayes_" + k: v for k, v in measure(test.spam, bayes(pd.concat([train, val]), test)).items()}}
    (MODEL / "words.json").write_text(json.dumps(words))
    (MODEL / "report.json").write_text(json.dumps({"facts": facts, "level": level}, indent=1))
    pick = test.assign(points=points, said=said.astype(int))
    pick = pick[~pick.text.str.contains(r"18|16\+|sex|porn|horny|dog|adult|babe|fantas|dating|weed|chat", case=False)]   # the page is for everybody
    pick = pick.groupby(["spam", "said"]).head(30)
    (MODEL / "examples.json").write_text(pick.to_json(orient="records", indent=1))
    print(json.dumps(facts, indent=1), level)


if __name__ == "__main__":
    main()
