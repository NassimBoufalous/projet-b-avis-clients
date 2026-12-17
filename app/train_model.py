"""
Entraînement et sérialisation du modèle de production (Jour 4, activité 4.1).

Usage (depuis le dossier app/, environnement activé) :
    python train_model.py
Produit :
    models/model.joblib   le Pipeline COMPLET (préparation + modèle) : l'API lui donne des données BRUTES
    models/model.json     la fiche du modèle (version, données, métriques de test, seuil...)
"""
from __future__ import annotations

import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

from api.features import nettoyer

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in [HERE, *HERE.parents] if (p / "data" / "processed").is_dir())
DATA = ROOT / "data" / "processed"
MODELS = HERE / "models"
SEED = 42
MODEL_VERSION = "1.0.0"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def main() -> None:
    # TODO 4.1.a — Charger les données du projet avec un chemin relatif à DATA.
    fichier = DATA / "projet_B" / "amazon_reviews_30k.csv"
    df = pd.read_csv(fichier)
    # Texte BRUT (titre + contenu) : le nettoyage est fait DANS le pipeline (preprocessor=nettoyer)
    X = df["title"].fillna("") + ". " + df["content"].fillna("")
    y = df["label"]

    # TODO 4.1.b — Reproduire EXACTEMENT le découpage du J3 (développement / test).
    X_temp, X_test, y_temp, y_test = train_test_split(X, y, test_size=0.20, stratify=y, random_state=SEED)
    X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=0.25, stratify=y_temp,
                                                      random_state=SEED)
    X_dev = pd.concat([X_train, X_val])
    y_dev = pd.concat([y_train, y_val])

    # TODO 4.1.c — Construire le Pipeline COMPLET avec le modèle optimisé du J3 (et choisir le seuil hors-échantillon).
    modele = Pipeline([
        ("tfidf", TfidfVectorizer(preprocessor=nettoyer, ngram_range=(1, 2), min_df=3, sublinear_tf=True)),
        ("model", LogisticRegression(C=8, max_iter=2000)),
    ])
    seuil = 0.5   # retenu au J3 (étape 3.2.c) : classes équilibrées, coûts d'erreur comparables

    # TODO 4.1.d — Entraîner sur le jeu de développement et évaluer UNE fois sur le test.
    modele.fit(X_dev, y_dev)
    proba = modele.predict_proba(X_test)[:, 1]
    pred = (proba >= seuil).astype(int)
    metriques = {
        "accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "precision": round(float(precision_score(y_test, pred)), 4),
        "recall": round(float(recall_score(y_test, pred)), 4),
        "f1": round(float(f1_score(y_test, pred)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, proba)), 4),
    }
    print(f"Jeu de développement : {len(X_dev)} avis | test : {len(X_test)} avis")
    print("Métriques de test :", metriques)

    # TODO 4.1.e — Sérialiser le Pipeline dans models/model.joblib et écrire la fiche models/model.json.
    fiche = {
        "model_name": "sentiment_avis_tfidf_logistique",
        "model_version": MODEL_VERSION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "scikit_learn": sklearn.__version__,
        "random_state": SEED,
        "training_data": fichier.relative_to(ROOT).as_posix(),
        "training_data_sha256": sha256(fichier),
        "n_dev_rows": int(len(X_dev)),
        "n_test_rows": int(len(X_test)),
        "positive_rate_dev": round(float(y_dev.mean()), 4),
        "features": {"text": "titre + '. ' + contenu de l'avis, texte brut en anglais (3 à 5 000 caractères)"},
        "preprocessing": "api.features.nettoyer (minuscules, URL et ponctuation retirées, mots vides conservés)",
        "estimator": {"vectorizer": "TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True)",
                      "classifier": "LogisticRegression(C=8, max_iter=2000)"},
        "target": {"0": "negative (1-2 étoiles)", "1": "positive (4-5 étoiles)"},
        "decision_threshold": seuil,
        "ambiguity_zone": [0.4, 0.6],
        "test_metrics": metriques,
        "limits": [
            "classe la polarité d'un avis ; ne détecte PAS les faux avis",
            "anglais uniquement",
            "pas de classe neutre (avis 3 étoiles absents de l'entraînement)",
            "négations, ironie et avis mitigés mal compris (modèle sac de mots)",
            "échantillon équilibré 50/50 : la proportion réelle d'avis négatifs peut différer",
        ],
    }
    MODELS.mkdir(exist_ok=True)
    joblib.dump(modele, MODELS / "model.joblib", compress=3)
    (MODELS / "model.json").write_text(json.dumps(fiche, indent=2, ensure_ascii=False), encoding="utf-8")
    for f in sorted(MODELS.glob("model.*")):
        print(f"{f.name:<14} {f.stat().st_size / 1024:8.1f} Ko")


if __name__ == "__main__":
    main()
