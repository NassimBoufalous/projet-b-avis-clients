# Preuves du Jour 4

| Fichier | Ce qu'il montre | Test du TP |
|---|---|---|
| `recette_api.md` | 9 requêtes curl envoyées à l'API lancée avec uvicorn, avec les réponses réelles : cas nominal 200, texte trop court 422, champ manquant 422, champ en trop 422, texte sans mot 400, avertissements | T4.3, T4.4 |
| `01_swagger_docs.png` | la page /docs générée par FastAPI avec les routes /health et /predict | T4.3 |
| `02_swagger_predict_200.png` | « Try it out » sur POST /predict avec l'exemple du schéma : code 200, sentiment positive, probabilité 0,9991 | T4.3 |
| `pytest.txt` | sortie de `pytest -v` : 10 tests de l'API, tous verts | T4.6 |
