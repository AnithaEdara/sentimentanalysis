from model import SentimentModel

def main():
    m = SentimentModel()
    print('classes_', m.model.classes_)
    samples = [
        'I love your product!',
        'This is terrible and broken',
        'When will the feature be available?',
        'Great service and fast response',
    ]
    for s in samples:
        vec = m.vectorizer.transform([m.preprocess(s)])
        probs = m.model.predict_proba(vec)[0]
        print(s)
        for cls, p in zip(m.model.classes_, probs):
            print(f'  {cls}: {p:.4f}')
        print('  predicted ->', m.model.classes_[probs.argmax()])

if __name__ == '__main__':
    main()
