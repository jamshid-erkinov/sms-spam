import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.app import app  # noqa: E402
from backend.words import split  # noqa: E402

client = TestClient(app)


def ask(text):
    reply = client.post("/api/predict", json={"text": text})
    assert reply.status_code == 200, (text, reply.text)
    return reply.json()


def test_pages():
    assert client.get("/").status_code == 200
    f = client.get("/api/report").json()["facts"]
    assert f["caught"] > f["base_caught"] and f["f1"] > f["base_f1"] and f["false"] < 1


def test_messages():
    for text in ("Congratulations! You have won a £1000 prize. Call 09061701461 now to claim", "FREE ringtone! Text TONE to 87131 now, only £1.50 per week"):
        assert ask(text)["spam"], text
    for text in ("I'll be home at 7, can you buy some bread?", "Happy birthday my dear! See you at the weekend", "Sorry, I'm in a meeting. I will call you later"):
        assert not ask(text)["spam"], text


def test_more_bait_more_points():
    assert ask("You won a prize, call 09061701461")["points"] > ask("You won, call me")["points"]


def test_words_are_places_in_the_text():
    r = ask("URGENT! Claim your £900 prize. Call 09061702893")
    assert r["words"] and all(r["text"][w["begin"]:w["end"]].strip() for w in r["words"])
    assert [w for w, _, _ in split("Call 0800 now!")] == ["call", "#4", "now", "!"]


def test_the_app_repeats_the_tested_answers():
    for x in client.get("/api/report").json()["examples"]:
        assert ask(x["text"])["spam"] == bool(x["said"])


def test_strange_input():
    for text in ("", "   ", "x" * 1001):
        assert client.post("/api/predict", json={"text": text}).status_code == 422
    assert not ask("👍")["spam"] and "spam" in ask("салом " * 150)
