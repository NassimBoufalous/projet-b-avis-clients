# Projet B — Analyse automatique du sentiment des avis clients

Module Intelligence Artificielle — Machine Learning, IPSSI (Mastère Dév, Data & IA).
Auteurs : ADDI Younes, Nassim BOUFALOUS.

## Objectif

Le service client reçoit trop d'avis pour tous les lire. On classe automatiquement chaque avis Amazon (en anglais)
en **positif** ou **négatif** pour traiter en priorité les avis négatifs. Le modèle retenu est un pipeline
TF-IDF (mots et paires de mots) + régression logistique, servi par une API FastAPI et une interface Streamlit.

Performances sur le jeu de test (6 000 avis jamais vus pendant les choix) :

| accuracy | precision | recall | F1 | ROC AUC |
|---|---|---|---|---|
| 0,903 | 0,907 | 0,897 | 0,902 | 0,965 |

Intervalle de confiance à 95 % de l'accuracy (bootstrap, J3) : [0,895 ; 0,910].

## Limites (à lire avant d'utiliser le modèle)

- Il classe la polarité d'un avis ; il **ne détecte pas les faux avis**.
- Anglais uniquement. Pas de classe neutre (les avis 3 étoiles ne sont pas dans les données).
- Modèle « sac de mots » : les négations (« not bad »), l'ironie et les avis mitigés sont souvent mal classés.
  L'API ajoute un avertissement quand la probabilité est entre 0,4 et 0,6 ou quand le texte fait moins de 4 mots.
- Données équilibrées 50/50 : en production la part réelle d'avis négatifs peut être différente.

## Structure du dépôt

```text
3_PROJET_B_REVIEWS/
├── README.md                  ce fichier
├── CONTRIBUTIONS.md           qui a fait quoi, par jour
├── note_methodologique.pdf    note de 5 pages (démarche, résultats, MLOps)
├── requirements.txt           dépendances (Python 3.11)
├── notebooks/tp/              TP_J1_B, TP_J2_B, TP_J3_B exécutés
├── notebooks/cours/           notebooks de démonstration du cours (fournis)
├── outputs/J1 J2 J3/          tableaux produits par les notebooks
├── models/                    modele_optimise.joblib (J3)
├── app/                       Jour 4
│   ├── train_model.py         entraîne et sauvegarde le pipeline -> app/models/model.joblib + model.json
│   ├── api/                   FastAPI : features.py, schemas.py (contrat), main.py (routes)
│   ├── webapp/app.py          interface Streamlit (appelle l'API)
│   ├── tests/                 tests pytest de l'API
│   ├── requirements.txt       dépendances de l'application
│   └── Dockerfile, docker-compose.yml   fournis par le kit
└── preuves_J4/                captures, recette de l'API, sortie pytest
```

## Données

Le dossier `data/` n'est pas versionné (trop volumineux). Il faut le récupérer dans le kit du formateur et le
placer à la racine du projet. Le fichier utilisé est :

```text
data/processed/projet_B/amazon_reviews_30k.csv     30 000 avis, colonnes label (0/1), title, content
```

Source : Hugging Face `fancyzhx/amazon_polarity` (Zhang, Zhao, LeCun, 2015 ; avis collectés par McAuley et Leskovec,
2013), licence Apache 2.0, https://huggingface.co/datasets/fancyzhx/amazon_polarity. Échantillon équilibré de
30 000 avis fourni dans le kit. Les notebooks et `train_model.py` cherchent automatiquement le dossier `data/processed`
dans le dossier courant ou ses parents : il faut donc les lancer depuis l'intérieur du projet.

## Installation

Python 3.11. Depuis la racine du projet :

```bash
python -m venv .venv
```

```bash
.venv\Scripts\Activate.ps1          # Windows PowerShell   (Linux / macOS : source .venv/bin/activate)
```

```bash
python -m pip install -r requirements.txt
```

Le fichier `requirements.txt` de la racine contient tout (notebooks et application). Pour l'application seule :
`pip install -r app/requirements.txt`.

## Lancement, dans l'ordre

Toutes les commandes se lancent depuis le dossier `app/`, environnement activé.

```bash
cd app
```

1. Entraîner et sauvegarder le modèle (quelques secondes) :

```bash
python train_model.py
```

Sortie attendue : `Métriques de test : {'accuracy': 0.9028, 'precision': 0.9073, 'recall': 0.8973, 'f1': 0.9023, 'roc_auc': 0.9653}`.

2. Vérifier que le modèle se recharge dans un autre processus :

```bash
python -c "import joblib; print(type(joblib.load('models/model.joblib')))"
```

3. Lancer l'API (documentation interactive sur http://127.0.0.1:8000/docs) :

```bash
uvicorn api.main:app --reload
```

4. Dans un deuxième terminal (environnement activé, dossier `app/`), lancer l'interface (http://localhost:8501) :

```bash
streamlit run webapp/app.py
```

5. Lancer les tests :

```bash
pytest -q
```

Résultat attendu : `10 passed` (sans le modèle entraîné, les tests qui en ont besoin sont marqués « skipped »).

## Exemple de requête

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "Great product, works exactly as described. Fast delivery."}'
```

Réponse réelle :

```json
{"sentiment":"positive","positive_probability":0.9991,"model_version":"1.0.0","warnings":[]}
```

Sous PowerShell, `curl` est un alias d'une autre commande : utiliser `curl.exe` ou la page /docs (« Try it out »).

Routes de l'API :

| Route | Rôle |
|---|---|
| GET /health | état du service et version du modèle |
| POST /predict | `{"text": "..."}` (3 à 5 000 caractères) -> sentiment, probabilité, version, avertissements |

Codes d'erreur : 422 si la requête ne respecte pas le contrat (champ manquant, en trop, texte trop court ou trop
long), 400 si le texte ne contient aucun mot exploitable, 503 si le modèle n'est pas chargé, 500 pour une erreur
interne (message générique, détail dans les logs du serveur).
