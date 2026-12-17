import json, os, re, datetime
import joblib, pandas as pd
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
BASE = os.path.dirname(os.path.abspath(__file__))
MODEL = joblib.load(os.path.join(BASE, "model", "water_model.joblib"))
REPORTS = os.path.join(BASE, "data", "reports.json")
FEATURES = ["ph", "turbidity", "tds", "hardness", "nitrate", "chlorine", "coliform"]
LABELS = ["Safe", "Caution", "Unsafe"]

# (name, unit, acceptable range text, check function -> status)
def explain(v):
    issues, tips = [], []
    if v["coliform"] == 1:
        issues.append("Bacteria (coliform) detected - possible faecal contamination")
        tips.append("Boil water for at least 1 minute or use a certified purifier before drinking")
    if v["ph"] < 6.5 or v["ph"] > 8.5:
        issues.append(f"pH {v['ph']} is outside the BIS range 6.5-8.5")
        tips.append("Check pipes/source; acidic or alkaline water can corrode pipes and cause taste issues")
    if v["turbidity"] > 1:
        issues.append(f"Turbidity {v['turbidity']} NTU is above 1 NTU")
        tips.append("Filter through a clean cloth/candle filter, then boil or disinfect")
    if v["tds"] > 500:
        issues.append(f"TDS {v['tds']} mg/L is above 500 mg/L")
        tips.append("Use an RO purifier if TDS is consistently high")
    if v["hardness"] > 200:
        issues.append(f"Hardness {v['hardness']} mg/L is above 200 mg/L")
        tips.append("Use a water softener; hard water is mainly a scaling issue")
    if v["nitrate"] > 30:
        issues.append(f"Nitrate {v['nitrate']} mg/L is high (limit 45 mg/L) - risky for infants")
        tips.append("Do not use for infant formula; boiling does NOT remove nitrate")
    if v["chlorine"] > 1:
        issues.append(f"Residual chlorine {v['chlorine']} mg/L is above 1 mg/L")
        tips.append("Let water stand uncovered or use an activated-carbon filter")
    if v["chlorine"] < 0.05 and v["coliform"] == 0:
        issues.append("Almost no residual chlorine - no protection against later contamination")
    return issues, tips

@app.route("/")
def home():
    return render_template("index.html")

@app.post("/api/predict")
def predict():
    d = request.get_json(force=True)
    try:
        v = {k: float(d[k]) for k in FEATURES}
    except (KeyError, ValueError, TypeError):
        return jsonify(error="Please fill all fields with valid numbers"), 400
    proba = MODEL.predict_proba(pd.DataFrame([v])[FEATURES])[0]
    cls = int(proba.argmax())
    issues, tips = explain(v)
    return jsonify(risk=LABELS[cls], confidence=round(float(proba[cls]) * 100, 1),
                   probabilities={LABELS[i]: round(float(p) * 100, 1) for i, p in enumerate(proba)},
                   issues=issues, advice=tips or ["Water looks fine. Keep storage containers clean and covered."])

def load_reports():
    if os.path.exists(REPORTS):
        with open(REPORTS) as f: return json.load(f)
    return []

@app.get("/api/reports")
def reports():
    return jsonify(load_reports())

@app.post("/api/report")
def report():
    d = request.get_json(force=True)
    area = re.sub(r"[^\w\s,.-]", "", str(d.get("area", "")).strip())[:60]
    if not area: return jsonify(error="Area is required"), 400
    r = load_reports()
    r.append({"area": area, "issue": str(d.get("issue", "Other"))[:40],
              "note": str(d.get("note", ""))[:200],
              "time": datetime.datetime.now().strftime("%d %b %Y %H:%M")})
    with open(REPORTS, "w") as f: json.dump(r, f, indent=1)
    return jsonify(ok=True, total=len(r))

FAQ = [
    (["boil", "boiling"], "Boil water at a rolling boil for at least 1 minute. This kills bacteria and viruses but does not remove chemicals like nitrate or heavy metals."),
    (["ph"], "Safe drinking water has a pH of 6.5 to 8.5 (BIS IS 10500). Outside this range water may taste bad or corrode pipes."),
    (["tds"], "TDS is total dissolved solids. Under 500 mg/L is acceptable; above 2000 mg/L is not permitted without an alternative source."),
    (["turbid", "cloudy", "muddy"], "Cloudy water can hide germs. Let it settle, filter through clean cloth, then boil or disinfect."),
    (["bacteria", "coliform", "ecoli", "e. coli"], "Coliform bacteria mean the water may be contaminated by sewage. Do not drink without boiling or purifying, and report it."),
    (["nitrate", "baby", "infant"], "High nitrate is dangerous for infants. Boiling increases nitrate concentration - use a safe alternate source."),
    (["tank", "clean"], "Clean household water tanks every 3-6 months and keep them covered."),
    (["report", "complain"], "Use the 'Report Unsafe Water' tab to log a problem in your area. Reports appear on the community dashboard."),
]

@app.post("/api/chat")
def chat():
    q = str(request.get_json(force=True).get("message", "")).lower()
    for keys, ans in FAQ:
        if any(k in q for k in keys): return jsonify(reply=ans)
    return jsonify(reply="I can help with pH, TDS, turbidity, bacteria, nitrate, boiling, tank cleaning and reporting problems. Try asking about one of these.")

if __name__ == "__main__":
    app.run(debug=True)
