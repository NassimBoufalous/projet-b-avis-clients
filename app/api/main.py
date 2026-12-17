"""
API REST de prédiction — Jour 4, activités 4.2 et 4.3.

Lancement (depuis le dossier app/, après python train_model.py) :
    uvicorn api.main:app --reload
Documentation interactive : http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from .features import nettoyer
from .schemas import PredictionInput, PredictionOutput

BASE = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE / "models" / "model.joblib"
META_PATH = BASE / "models" / "model.json"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s — %(message)s")
log = logging.getLogger("api")

app = FastAPI(title="API — polarité d'un avis client (projet B)", version="1.0.0",
              description="Classe un avis client (anglais) en positif ou négatif. "
                          "Ce modèle classe la polarité ; il ne détecte pas les faux avis.")

# Le modèle est chargé UNE fois au démarrage ; s'il est absent, l'API démarre quand même (/health le signale).
model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
meta = json.loads(META_PATH.read_text(encoding="utf-8")) if META_PATH.exists() else {"model_version": "absent"}
SEUIL = float(meta.get("decision_threshold", 0.5))
ZONE_AMBIGUE = tuple(meta.get("ambiguity_zone", [0.4, 0.6]))


@app.get("/health")
def health() -> dict:
    """Fourni : état du service."""
    return {"status": "ok", "model_loaded": model is not None, "model_version": meta.get("model_version")}


# TODO 4.3.a — Gestion des erreurs : 503 si le modèle est absent, 400 pour une règle métier,
#              gestionnaire global qui renvoie un 500 générique et journalise la trace côté serveur.
def modele_disponible() -> None:
    """503 : le service ne peut pas répondre tant que le modèle n'est pas chargé."""
    if model is None:
        raise HTTPException(status_code=503, detail="Modèle non chargé : lancez d'abord python train_model.py")


@app.exception_handler(Exception)
async def erreur_interne(request: Request, exc: Exception) -> JSONResponse:
    """500 générique : la trace est journalisée côté serveur, jamais renvoyée au client."""
    log.exception("Erreur interne sur %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Erreur interne du serveur"})


def predire(texte: str) -> PredictionOutput:
    """Prédiction d'un avis : règle métier, modèle, seuil, avertissements."""
    # 400 : la requête respecte le contrat (sinon 422) mais ne contient aucun mot exploitable (ex. « !!! »)
    if not nettoyer(texte):
        raise HTTPException(status_code=400, detail="Le texte ne contient aucun mot exploitable (lettres ou chiffres).")

    # TODO 4.2.b — Construire l'entrée du modèle, prédire, appliquer le seuil, renvoyer PredictionOutput.
    proba = float(model.predict_proba([texte])[0, 1])
    sentiment = "positive" if proba >= SEUIL else "negative"

    # TODO 4.2.c — Ajouter les avertissements métier (voir le document de TP).
    warnings = []
    if len(texte.split()) < 4:
        warnings.append("prédiction peu fiable : texte de moins de 4 mots")
    if ZONE_AMBIGUE[0] <= proba <= ZONE_AMBIGUE[1]:
        warnings.append("avis ambigu : probabilité entre 0,4 et 0,6, relecture humaine conseillée")

    return PredictionOutput(sentiment=sentiment, positive_probability=round(proba, 4),
                            model_version=meta.get("model_version", "inconnue"), warnings=warnings)


@app.post("/predict", response_model=PredictionOutput)
def predict(payload: PredictionInput) -> PredictionOutput:
    modele_disponible()
    return predire(payload.text)

