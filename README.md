# Spam or a friend?

Paste an English SMS. The app says if it is spam and marks the words that gave it away.

| Tested on 1,276 messages, 151 of them spam | Spam caught | Normal messages lost |
|---|---|---|
| Rule: a bait word and a long number | 75.5% | 0.2% |
| Naive Bayes | 91.4% | 1.0% |
| GRU | **92.7%** | **0.5%** |

## Run it on your computer

You need Python 3.12. In this folder:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.app:app --port 8000
```

Then open http://localhost:8000. To run the tests, open the notebook or train again:

```bash
pip install -r requirements-train.txt
pytest
python train/train.py
```

Training takes a few minutes on a CPU. The model is small (460 KB) and lies in `model/`.

## Data

- SMS Spam Collection, T. Almeida and J. M. Gómez Hidalgo, 2011, UCI, CC BY 4.0: https://archive.ics.uci.edu/dataset/228/sms+spam+collection

Repeated messages are removed before the split.

## Limits

English only, and the messages are about twenty years old: no fake bank links, no parcel tricks. The difference from Naive Bayes is two or three messages.

Code: MIT, Jamshid Erkinov. Live: https://jamshidbek-ml.work/sms-spam
