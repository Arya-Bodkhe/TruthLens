from src.predictor import predict_news

sample_news = """
The government announced a new economic policy
to improve employment opportunities.
"""

result = predict_news(sample_news)

print("\nTruthLens Prediction")
print("--------------------")

print("Result:", result["prediction"])
print("Confidence:", result["confidence"])

print("\nInfluential Words:")

for item in result["explanations"]:
    print(
        item["word"],
        "| Contribution:", round(item["contribution"], 4),
        "| Supports:", item["direction"]
    )