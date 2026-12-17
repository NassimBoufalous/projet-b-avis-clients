"""
Interface Streamlit — Jour 4, activité 4.4.

L'interface NE charge PAS le modèle : elle APPELLE l'API (séparation front / back).
Lancement (depuis app/, l'API étant démarrée dans un autre terminal) :
    streamlit run webapp/app.py
Variable d'environnement : API_URL (défaut http://127.0.0.1:8000)
"""
from __future__ import annotations

import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 10

st.set_page_config(page_title="Sentiment des avis", page_icon="💬")
st.title("Polarité d'un avis client")


def appeler_api(methode: str, chemin: str, donnees: dict | None = None):
    """Appel HTTP avec messages d'erreur compréhensibles."""
    # TODO 4.4.c — Gérer : API injoignable (message clair, pas de plantage), 422 (champs refusés), autres codes >= 400.
    try:
        r = requests.request(methode, f"{API_URL}{chemin}", json=donnees, timeout=TIMEOUT)
    except requests.exceptions.RequestException:
        st.error(f"API injoignable à l'adresse {API_URL}. "
                 "Démarrez-la depuis le dossier app/ : uvicorn api.main:app --reload")
        return None
    if r.status_code == 422:
        st.error("Données refusées par l'API :")
        for err in r.json().get("detail", []):
            champ = " > ".join(str(x) for x in err.get("loc", []) if x != "body") or "requête"
            st.write(f"- **{champ}** : {err.get('msg')}")
        return None
    if r.status_code >= 400:
        try:
            detail = r.json().get("detail", r.text)
        except ValueError:
            detail = r.text
        st.error(f"Erreur {r.status_code} : {detail}")
        return None
    return r.json()


with st.sidebar:
    st.subheader("État du service")
    etat = appeler_api("GET", "/health")
    if etat:
        st.success(f"API joignable — modèle {'chargé' if etat['model_loaded'] else 'NON chargé'} (version {etat['model_version']})")

# TODO 4.4.d — Afficher en permanence les limites du modèle.
st.info("Ce modèle classe la polarité (positif / négatif) d'un avis ; il ne détecte pas les faux avis. "
        "Avis en anglais uniquement, pas de classe neutre ; les négations et l'ironie peuvent le tromper.")

# TODO 4.4.a — Créer les widgets de saisie adaptés aux variables attendues par l'API.
texte = st.text_area("Avis client (en anglais, titre et texte)",
                     value="Great product, works exactly as described. Fast delivery.",
                     height=150, max_chars=5000)
donnees = {"text": texte}

# TODO 4.4.b — Au clic, envoyer la requête à POST /predict et afficher le résultat de façon compréhensible (st.metric).
if st.button("Prédire", type="primary"):
    resultat = appeler_api("POST", "/predict", donnees)
    if resultat:
        positif = resultat["sentiment"] == "positive"
        col1, col2 = st.columns(2)
        col1.metric("Sentiment prédit", "Positif" if positif else "Négatif")
        col2.metric("Probabilité que l'avis soit positif", f"{resultat['positive_probability']:.1%}")
        st.progress(resultat["positive_probability"])
        if not positif:
            st.markdown("➡️ Avis à traiter en priorité par le service client.")
        for w in resultat["warnings"]:
            st.warning(w)
        st.caption(f"Version du modèle : {resultat['model_version']}")
