from .stresses import StressPredictor
from .dataset import vowel_feat
import joblib
from pathlib import Path
from catboost import CatBoostClassifier
import numpy as np


class MLStressPredictor(StressPredictor):
    def __init__(self, models_dir):
        models_dir = Path(models_dir)
        pipeline = joblib.load(models_dir / "stress_pipeline.joblib")

        self.vectorizer = pipeline["vectorizer"]
        self.poly = pipeline["poly"]
        self.model = pipeline["model"]

        self.cat = CatBoostClassifier()
        self.cat.load_model(str(models_dir / "catboost.cbm"))

    def predict(self, word):
        features = vowel_feat(word)

        if not features:
            return None

        X = self.vectorizer.transform(features)
        X_poly = self.poly.transform(X)
        prob_poly = self.model.predict_proba(X_poly)[:, 1]

        X_cat = X.tocsr().copy()
        X_cat.indices = X_cat.indices.astype(np.int32)
        X_cat.indptr = X_cat.indptr.astype(np.int32)

        prob_cat = self.cat.predict_proba(X_cat)[:, 1]

        prob_ens = 0.7 * prob_poly + 0.3 * prob_cat

        return int(np.argmax(prob_ens))

