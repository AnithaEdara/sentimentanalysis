import re
import os
import string
import joblib
from nltk.corpus import stopwords
from nltk import download as nltk_download


class SentimentModel:
    def __init__(self, model_path=None, vect_path=None):
        base = os.path.dirname(__file__)
        self.model_path = model_path or os.path.join(base, "sentiment_model.pkl")
        self.vect_path = vect_path or os.path.join(base, "vectorizer.pkl")
        self.model = None
        self.vectorizer = None
        self.stopwords = set()
        self._ensure_nltk()
        self._load()

    def _ensure_nltk(self):
        try:
            self.stopwords = set(stopwords.words("english"))
        except Exception:
            nltk_download("stopwords")
            self.stopwords = set(stopwords.words("english"))

    def _load(self):
        if os.path.exists(self.model_path) and os.path.exists(self.vect_path):
            self.model = joblib.load(self.model_path)
            self.vectorizer = joblib.load(self.vect_path)

    def preprocess(self, text: str) -> str:
        if not isinstance(text, str):
            return ""
        t = text.lower()
        t = re.sub(r"[{}]".format(re.escape(string.punctuation)), " ", t)
        tokens = [w for w in t.split() if w and w not in self.stopwords]
        return " ".join(tokens)

    def predict(self, text: str):
        if not self.model or not self.vectorizer:
            raise RuntimeError("Model not loaded. Run training first.")
        proc = self.preprocess(text)
        vec = self.vectorizer.transform([proc])
        probs = self.model.predict_proba(vec)[0]
        idx = probs.argmax()
        label = self.model.classes_[idx]
        confidence = float(probs[idx])
        return label, confidence
