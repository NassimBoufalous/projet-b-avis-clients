# Recette de l'API (J4)

API lancée avec `uvicorn api.main:app --reload` depuis app/, le 17/12/2026. Réponses réelles copiées telles quelles.

### 1. Cas nominal : avis positif

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "Great product, works exactly as described. Fast delivery."}'
```

Réponse :

```
{"sentiment":"positive","positive_probability":0.9991,"model_version":"1.0.0","warnings":[]}
(code HTTP 200)
```

### 2. Avis négatif

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "Terrible quality, it broke after one day. Waste of money, do not buy."}'
```

Réponse :

```
{"sentiment":"negative","positive_probability":0.0,"model_version":"1.0.0","warnings":[]}
(code HTTP 200)
```

### 3. Texte trop court (2 caractères) : 422

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "ok"}'
```

Réponse :

```
{"detail":[{"type":"string_too_short","loc":["body","text"],"msg":"String should have at least 3 characters","input":"ok","ctx":{"min_length":3}}]}
(code HTTP 422)
```

### 4. Champ manquant : 422

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{}'
```

Réponse :

```
{"detail":[{"type":"missing","loc":["body","text"],"msg":"Field required","input":{}}]}
(code HTTP 422)
```

### 5. Champ en trop : 422

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "Great product, works fine.", "label": 1}'
```

Réponse :

```
{"detail":[{"type":"extra_forbidden","loc":["body","label"],"msg":"Extra inputs are not permitted","input":1}]}
(code HTTP 422)
```

### 6. Texte sans mot exploitable : 400 (règle métier)

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "!!! ???"}'
```

Réponse :

```
{"detail":"Le texte ne contient aucun mot exploitable (lettres ou chiffres)."}
(code HTTP 400)
```

### 7. Un seul mot : avertissement

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "Excellent"}'
```

Réponse :

```
{"sentiment":"positive","positive_probability":1.0,"model_version":"1.0.0","warnings":["prédiction peu fiable : texte de moins de 4 mots"]}
(code HTTP 200)
```

### 8. Avis mitigé : zone ambiguë

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "Good story but the ending was a letdown."}'
```

Réponse :

```
{"sentiment":"positive","positive_probability":0.5686,"model_version":"1.0.0","warnings":["avis ambigu : probabilité entre 0,4 et 0,6, relecture humaine conseillée"]}
(code HTTP 200)
```

### 9. GET /health

```bash
curl -X GET http://127.0.0.1:8000/health
```

Réponse :

```
{"status":"ok","model_loaded":true,"model_version":"1.0.0"}
(code HTTP 200)
```

## Bilan

- Les 4 cas demandés (nominal, hors bornes, champ manquant, champ en trop) répondent comme prévu : 200, 422, 422, 422.
- 422 = la requête ne respecte pas le contrat (Pydantic, avant le modèle). 400 = la requête est bien formée mais refusée par une règle métier (aucun mot exploitable après nettoyage).
- Les deux avertissements métier apparaissent : texte de moins de 4 mots (cas 7) et avis ambigu entre 0,4 et 0,6 (cas 8).
