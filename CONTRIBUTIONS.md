# Contributions — Projet B (Avis clients)

Groupe : ADDI Younes, Nassim BOUFALOUS

## Jour 1 — `notebooks/tp/TP_J1_B.ipynb`

| Étapes | Réalisé par |
|---|---|
| 1.1.a – 1.1.e (problématique) et 1.2.a – 1.2.f (qualification, tableau qualité) | Nassim |
| 1.3.a – 1.3.f (analyse exploratoire, nettoyage, termes discriminants) | Younes |
| 1.4.a – 1.4.e (séparation, TF-IDF, démonstration de la fuite, dataset nettoyé) | Younes |
| 1.5.a – 1.5.e (régressions daily_sales, premier modèle) | Nassim |
| Questions de recul, bonus C1.1, C1.2, A1.1, A1.2 | Nassim et Younes |

Fichiers produits : `outputs/J1/tableau_qualite.csv`, `outputs/J1/dataset_clean.csv`.

## Jour 2 — `notebooks/tp/TP_J2_B.ipynb`

| Étapes | Réalisé par |
|---|---|
| 2.1.a – 2.1.d (protocole, fonction d'évaluation, référence naïve, métrique) | Nassim |
| 2.2.a – 2.2.c (Naive Bayes, régression logistique, SVM linéaire) | Nassim |
| 2.3.a – 2.3.c (tableau comparatif, courbe de complexité, diagnostic) | Nassim |
| 2.4.a – 2.4.f (segmentation K-Means, choix de k, noms, Ward, export) | Younes |
| 2.5.a – 2.5.b (interprétation des coefficients, justification du modèle) | Nassim |
| Questions de recul | Nassim et Younes |

Fichiers produits : `outputs/J2/tableau_comparatif.csv`, `outputs/J2/segments.csv`.

## Jour 3 — `notebooks/tp/TP_J3_B.ipynb`

| Étapes | Réalisé par |
|---|---|
| 3.1.a – 3.1.c (jeu de développement, validation croisée, significativité des écarts) | Nassim |
| 3.2.a – 3.2.c (recherche d'hyperparamètres, probabilités hors-échantillon, choix du seuil) | Nassim |
| 3.3.a – 3.3.g (évaluation finale sur le test, ROC, bootstrap, courbe d'apprentissage, sauvegarde) | Nassim |
| 3.4.a – 3.4.e (MLP Keras : entrées, architecture, EarlyStopping, courbes, évaluation) | Younes |
| 3.5.a – 3.5.c (diagnostic : réseau surdimensionné, taille de batch) | Younes |
| 3.6.a – 3.6.b (comparaison ML / DL, analyse des performances et des limites, questions de recul) | Nassim et Younes |

Fichiers produits : `models/modele_optimise.joblib`, `outputs/J3/comparaison_ml_dl.csv`.

## Jour 4 — `app/` et `preuves_J4/`

| Étapes | Réalisé par |
|---|---|
| 4.1.a – 4.1.f (train_model.py, pipeline complet, fiche model.json, rechargement) | Nassim |
| 4.2.a – 4.2.c et 4.3.a (contrat Pydantic, POST /predict, avertissements, erreurs 400 / 422 / 503 / 500) | Nassim |
| 4.3.b (recette manuelle de l'API dans /docs et avec curl, captures) | Nassim |
| 4.5.a – 4.5.e (tests pytest de l'API) | Nassim |
| 4.4.a – 4.4.d (WebApp Streamlit qui appelle l'API, gestion des erreurs, limites affichées, captures) | Younes |
| 4.6.a (README : objectif, limites, installation, commandes, requête curl réelle) | Younes |
| 4.6.b – 4.6.c (note méthodologique, réflexion MLOps, questions de recul) | Nassim et Younes |

Fichiers produits : `app/models/model.json` (+ `model.joblib`, régénérable), `preuves_J4/`, `README.md`, `note_methodologique.pdf`.
