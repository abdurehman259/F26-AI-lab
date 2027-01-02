import joblib
import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)
model = joblib.load("model.pkl")   # the full saved pipeline

NUMBERS = {"Age": (0, 80, float), "SibSp": (0, 8, int), "Parch": (0, 6, int), "Fare": (0, 513, float)}
CHOICES = {"Pclass": ["1", "2", "3"], "Sex": ["male", "female"], "Embarked": ["S", "C", "Q"]}

PAGE = """
<!doctype html><title>Titanic Survival Estimator</title>
<style>body{font-family:Arial;max-width:420px;margin:20px auto}
input,select,button{width:100%;padding:7px;margin:3px 0 10px;box-sizing:border-box}
div{padding:12px}</style>
<h2>Titanic Survival Estimator</h2>
<form method="post" novalidate>
{% for n, (lo, hi, k) in numbers.items() %}
<label>{{ n }} ({{ lo }} to {{ hi }})</label><input name="{{ n }}" value="{{ form.get(n, '') }}">
{% endfor %}
{% for n, opts in choices.items() %}
<label>{{ n }}</label><select name="{{ n }}">
{% for o in opts %}<option {% if form.get(n) == o %}selected{% endif %}>{{ o }}</option>{% endfor %}</select>
{% endfor %}
<button>Predict</button></form>
{% if error %}<div style="background:#fde8e8">{{ error }}</div>{% endif %}
{% if result %}<div style="background:#e6f4ea"><b>{{ result }}</b><br>
A model estimate from historical data, not a certain outcome.</div>{% endif %}
"""


@app.route("/", methods=["GET", "POST"])
def home():
    result = error = None
    if request.method == "POST":
        try:
            row = {}
            for n, (lo, hi, kind) in NUMBERS.items():
                try:
                    row[n] = kind(request.form.get(n, ""))
                except ValueError:
                    raise ValueError(f"Please enter a valid number for {n}.")
                if not lo <= row[n] <= hi:
                    raise ValueError(f"{n} must be between {lo} and {hi}.")
            for n, opts in CHOICES.items():
                if request.form.get(n) not in opts:
                    raise ValueError(f"Please choose a valid {n}.")
                row[n] = request.form[n]
            row["Pclass"] = int(row["Pclass"])
            survived = model.predict(pd.DataFrame([row]))[0]
            result = "Prediction: Survived" if survived == 1 else "Prediction: Did not survive"
        except ValueError as e:
            error = str(e)
    return render_template_string(PAGE, numbers=NUMBERS, choices=CHOICES,
                                  form=request.form, result=result, error=error)


if __name__ == "__main__":
    app.run()
