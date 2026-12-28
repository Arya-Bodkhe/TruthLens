import joblib
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

model = joblib.load(
    os.path.join(BASE_DIR, "models", "best_model.pkl")
)

vectorizer = joblib.load(
    os.path.join(BASE_DIR, "models", "tfidf_vectorizer.pkl")
)


def clean_text(text):
    text = text.lower()
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'http\S+|www\S+', '', text)
    text = re.sub(r'[^a-z\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def explain_prediction(news_vector, top_n=8):

    feature_names = vectorizer.get_feature_names_out()

    # Only linear models provide signed coefficients
    if not hasattr(model, "coef_"):
        return []

    coefficients = model.coef_[0]

    # Calculate each feature's contribution
    contributions = news_vector.toarray()[0] * coefficients

    active_indices = news_vector.nonzero()[1]

    explanations = []

    for index in active_indices:
        score = contributions[index]

        if score != 0:
            explanations.append({
                "word": feature_names[index],
                "contribution": float(score),
                "direction": (
                    "Real News" if score > 0 else "Fake News"
                )
            })

    explanations.sort(
        key=lambda x: abs(x["contribution"]),
        reverse=True
    )

    return explanations[:top_n]


def predict_news(news_text):

    if not news_text or not news_text.strip():
        raise ValueError("Please enter a news article.")

    cleaned_text = clean_text(news_text)

    if not cleaned_text:
        raise ValueError("Please enter valid news text.")

    news_vector = vectorizer.transform([cleaned_text])

    prediction = model.predict(news_vector)[0]

    result = "Real News" if prediction == 1 else "Fake News"

    confidence = None

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(news_vector)[0]
        confidence = float(max(probabilities) * 100)

    explanations = explain_prediction(news_vector)

    return {
        "prediction": result,
        "confidence": confidence,
        "explanations": explanations
    }