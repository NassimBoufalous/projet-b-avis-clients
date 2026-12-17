# Preuves du Jour 4

| Fichier | Ce qu'il montre | Test du TP |
|---|---|---|
| `recette_api.md` | 9 requêtes curl envoyées à l'API lancée avec uvicorn, avec les réponses réelles : cas nominal 200, texte trop court 422, champ manquant 422, champ en trop 422, texte sans mot 400, avertissements | T4.3, T4.4 |
| `01_swagger_docs.png` | la page /docs générée par FastAPI avec les routes /health et /predict | T4.3 |
| `02_swagger_predict_200.png` | « Try it out » sur POST /predict avec l'exemple du schéma : code 200, sentiment positive, probabilité 0,9991 | T4.3 |
| `pytest.txt` | sortie de `pytest -v` : 10 tests de l'API, tous verts | T4.6 |
| `03_webapp_prediction.png` | la WebApp appelle l'API : sidebar « API joignable », résultat Positif 99,9 %, limites du modèle affichées en permanence | 4.4 |
| `04_webapp_avis_ambigu.png` | avis mitigé « Good story but the ending was a letdown. » : 56,9 %, l'avertissement « avis ambigu » s'affiche | 4.4.b |
| `05_webapp_api_arretee.png` | API arrêtée : message clair « API injoignable » avec l'adresse et la commande de lancement, pas de plantage même après un clic sur Prédire | T4.5 |
