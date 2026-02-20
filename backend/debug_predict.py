import joblib
import os
from model import SentimentModel

def main():
    m = SentimentModel()
    print("=== MODEL INSPECTION ===")
    print(f"Model loaded: {m.model is not None}")
    print(f"Vectorizer loaded: {m.vectorizer is not None}")
    print(f"Classes: {m.model.classes_}")
    print(f"Number of classes: {len(m.model.classes_)}")
    print()

    test_cases = [
        "I love this product",
        "Worst experience ever",
        "This is very bad",
    ]

    print("=== DETAILED PREDICTION ANALYSIS ===")
    for text in test_cases:
        print(f"\nInput: '{text}'")
        proc = m.preprocess(text)
        print(f"  Preprocessed: '{proc}'")
        vec = m.vectorizer.transform([proc])
        print(f"  Vector shape: {vec.shape}")
        probs = m.model.predict_proba(vec)[0]
        print(f"  Raw probabilities: {probs}")
        print(f"  Classes array: {m.model.classes_}")
        idx = probs.argmax()
        print(f"  argmax index: {idx}")
        print(f"  Predicted class: {m.model.classes_[idx]}")
        print(f"  Confidence: {probs[idx]:.4f}")
        
        pred_label, conf = m.predict(text)
        print(f"  predict() returns: ({pred_label}, {conf})")

if __name__ == '__main__':
    main()
