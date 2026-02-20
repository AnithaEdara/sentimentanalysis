import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import nltk
from nltk.corpus import stopwords
import re
import string


BASE = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE, "sentiment_model.pkl")
VECT_PATH = os.path.join(BASE, "vectorizer.pkl")


def simple_preprocess(text):
    if not isinstance(text, str):
        return ""
    t = text.lower()
    t = re.sub(r"[{}]".format(re.escape(string.punctuation)), " ", t)
    try:
        sw = set(stopwords.words("english"))
    except LookupError:
        nltk.download("stopwords")
        sw = set(stopwords.words("english"))
    tokens = [w for w in t.split() if w and w not in sw]
    return " ".join(tokens)


def get_samples():
    # Expanded, high-quality labelled samples (40+ examples) to improve model reliability
    samples = [
        ("I love the new update, everything works smoothly now.", "Positive"),
        ("Your support helped me fix the issue quickly, thank you!", "Positive"),
        ("The product arrived damaged and I want a refund.", "Negative"),
        ("I'm very disappointed, the feature does not work at all.", "Negative"),
        ("When will this feature be available?", "Neutral"),
        ("Can you provide more documentation on setup?", "Neutral"),
        ("The app keeps crashing after login, please help.", "Negative"),
        ("Great service and fast response, highly recommend.", "Positive"),
        ("I can't find the billing section in my account.", "Neutral"),
        ("Thanks for resolving my ticket so quickly.", "Positive"),
        ("Still waiting for an update, no one replied to my email.", "Negative"),
        ("Is there a mobile app version?", "Neutral"),
        ("Fantastic product and excellent customer service.", "Positive"),
        ("This is the best purchase I've made this year.", "Positive"),
        ("Horrible experience, nothing works as advertised.", "Negative"),
        ("I want to cancel my subscription and get a refund.", "Negative"),
        ("Which plan includes priority support?", "Neutral"),
        ("How can I reset my password?", "Neutral"),
        ("Support team was unhelpful and rude.", "Negative"),
        ("The instructions are clear and easy to follow.", "Positive"),
        ("Please escalate this issue to a supervisor.", "Negative"),
        ("The dashboard loads quickly and looks great.", "Positive"),
        ("My account shows incorrect billing charges.", "Negative"),
        ("Thanks for the prompt assistance earlier.", "Positive"),
        ("Where can I download the API docs?", "Neutral"),
        ("The latest patch fixed many bugs, good job.", "Positive"),
        ("There's a typo in the onboarding email.", "Neutral"),
        ("The product stopped working after the update.", "Negative"),
        ("App is slow but still usable.", "Neutral"),
        ("Excellent onboarding experience, very satisfied.", "Positive"),
        ("I keep getting charged multiple times.", "Negative"),
        ("Any ETA on adding dark mode?", "Neutral"),
        ("Refund processed quickly, thank you.", "Positive"),
        ("I received the wrong item in my order.", "Negative"),
        ("Can you help me integrate with Zapier?", "Neutral"),
        ("Love the new UI, it's very intuitive.", "Positive"),
        ("The feature flag did not work for my account.", "Negative"),
        ("Please add more export formats.", "Neutral"),
        ("Support answered all my questions thoroughly.", "Positive"),
        ("This is unacceptable, I want compensation.", "Negative"),
    ]
    return samples


def train():
    data = get_samples()
    texts, labels = zip(*data)
    texts = [simple_preprocess(t) for t in texts]

    vect = TfidfVectorizer(ngram_range=(1, 2), max_features=5000)
    X = vect.fit_transform(texts)
    clf = LogisticRegression(max_iter=1000)
    clf.fit(X, labels)

    joblib.dump(clf, MODEL_PATH)
    joblib.dump(vect, VECT_PATH)
    print(f"Saved model to {MODEL_PATH}")
    print(f"Saved vectorizer to {VECT_PATH}")


if __name__ == "__main__":
    train()
