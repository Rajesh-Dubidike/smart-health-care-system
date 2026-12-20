from .preprocess import encode
from .train_model import MODEL_PATH, train
import joblib
def predict(symptoms):
    if not MODEL_PATH.exists():train()
    return joblib.load(MODEL_PATH).predict([encode(symptoms)])[0]
