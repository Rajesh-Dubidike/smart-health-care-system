"""Train a development-only synthetic baseline; it is not a clinical model."""
from pathlib import Path
import joblib
from sklearn.ensemble import RandomForestClassifier
from .preprocess import FEATURES

MODEL_PATH=Path(__file__).parent / "model" / "risk_classifier.joblib"
def train():
    # Explicitly synthetic scenarios for local software development only.
    x=[]; y=[]
    for mask in range(1 << len(FEATURES)):
        row=[(mask>>i)&1 for i in range(len(FEATURES))]
        severity=sum(row)+(3 if row[4] else 0)+(3 if row[5] else 0)
        y.append("High" if severity>=6 else "Medium" if severity>=3 else "Low");x.append(row)
    model=RandomForestClassifier(n_estimators=50,random_state=42).fit(x,y)
    MODEL_PATH.parent.mkdir(exist_ok=True);joblib.dump(model,MODEL_PATH);return MODEL_PATH
if __name__=="__main__":print(train())
