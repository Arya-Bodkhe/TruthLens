from flask import Flask, render_template, request
from src.model_evaluation import get_model_performance
from src.predictor import predict_news
from src.database import (
    initialize_database,
    save_prediction,
    get_prediction_history,
    get_prediction_stats
)

app = Flask(__name__)

# Initialize SQLite database
initialize_database()


# Homepage and News Analyzer
@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    error = None

    if request.method == "POST":

        news_text = request.form.get("news_text", "")

        try:
            result = predict_news(news_text)

            save_prediction(
                news_text,
                result["prediction"],
                result["confidence"]
            )

        except ValueError as e:
            error = str(e)

        except Exception:
            app.logger.exception("Prediction failed")
            error = "Something went wrong. Please try again."

    history = get_prediction_history()

    return render_template(
        "index.html",
        result=result,
        error=error,
        history=history
    )


# Analytics Dashboard
@app.route("/analytics")
def analytics():

    stats = get_prediction_stats()

    return render_template(
        "analytics.html",
        stats=stats
    )

@app.route("/model-performance")
def model_performance():

    performance = get_model_performance()

    return render_template(
        "model_performance.html",
        performance=performance
    )


# Run Flask Application
if __name__ == "__main__":
    app.run(debug=True)