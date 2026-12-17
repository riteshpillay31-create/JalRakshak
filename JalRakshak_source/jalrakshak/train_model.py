import pandas as pd, joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from data.generate_data import generate

FEATURES = ["ph", "turbidity", "tds", "hardness", "nitrate", "chlorine", "coliform"]
df = generate(); df.to_csv("data/water_quality.csv", index=False)
X_tr, X_te, y_tr, y_te = train_test_split(df[FEATURES], df.risk, test_size=0.2, random_state=1, stratify=df.risk)
clf = RandomForestClassifier(n_estimators=200, random_state=1, class_weight="balanced").fit(X_tr, y_tr)
pred = clf.predict(X_te)
print("Accuracy:", round(accuracy_score(y_te, pred), 4))
print(classification_report(y_te, pred, target_names=["Safe", "Caution", "Unsafe"]))
joblib.dump(clf, "model/water_model.joblib")
