import joblib
import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)
model = joblib.load("model.pkl")   # loaded once, never retrained

# allowed ranges, taken from the Lab 9 dataset
NUMBERS = {"age": (18, 64, int), "bmi": (15.96, 53.13, float), "children": (0, 5, int)}
CHOICES = {"sex": ["female", "male"], "smoker": ["no", "yes"],
           "region": ["northeast", "northwest", "southeast", "southwest"]}

PAGE = """
<!doctype html>
<title>Insurance Charge Estimator</title>
<style>
 body{font-family:Arial;max-width:420px;margin:30px auto;padding:0 12px}
 input,select,button{width:100%;padding:8px;margin:4px 0 12px;box-sizing:border-box}
 .ok{background:#e6f4ea;padding:12px}.bad{background:#fde8e8;padding:12px}
</style>
<h2>Insurance Charge Estimator</h2>
<form method="post" novalidate>
 {% for name, (low, high, kind) in numbers.items() %}
  <label>{{ name }} ({{ low }} to {{ high }})</label>
  <input name="{{ name }}" value="{{ form.get(name, '') }}">
 {% endfor %}
 {% for name, options in choices.items() %}
  <label>{{ name }}</label>
  <select name="{{ name }}">
   {% for o in options %}<option {% if form.get(name) == o %}selected{% endif %}>{{ o }}</option>{% endfor %}
  </select>
 {% endfor %}
 <button>Predict</button>
</form>
{% if error %}<div class="bad">{{ error }}</div>{% endif %}
{% if result %}<div class="ok"><b>Estimated charges: {{ result }}</b><br>
This is a model estimate, not a guaranteed cost.</div>{% endif %}
"""


def read_inputs(form):
    values = {}
    for name, (low, high, kind) in NUMBERS.items():
        try:
            values[name] = kind(form.get(name, ""))
        except ValueError:
            raise ValueError(f"Please enter a valid number for {name}.")
        if not low <= values[name] <= high:
            raise ValueError(f"{name} must be between {low} and {high}.")
    for name, options in CHOICES.items():
        if form.get(name) not in options:
            raise ValueError(f"Please choose a valid {name}.")
    # same encoding and column order as training
    row = {"age": values["age"], "sex": CHOICES["sex"].index(form["sex"]),
           "bmi": values["bmi"], "children": values["children"],
           "smoker": CHOICES["smoker"].index(form["smoker"])}
    for region in CHOICES["region"]:
        row["region_" + region] = int(form["region"] == region)
    return pd.DataFrame([row])[list(model.feature_names_in_)]


@app.route("/", methods=["GET", "POST"])
def home():
    result = error = None
    if request.method == "POST":
        try:
            value = model.predict(read_inputs(request.form))[0]
            if value < 0:
                error = "The model cannot give a reliable estimate for these values."
            else:
                result = f"{value:,.2f}"
        except ValueError as e:
            error = str(e)
    return render_template_string(PAGE, numbers=NUMBERS, choices=CHOICES,
                                  form=request.form, result=result, error=error)


if __name__ == "__main__":
    app.run()
