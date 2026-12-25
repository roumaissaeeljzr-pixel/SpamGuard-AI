# SpamGuard AI — Mini-projet DevOps & MLOps

Application de classification de SMS en anglais (ham/spam), basée sur TF-IDF et une régression logistique.
Rapport pédagogique : ne pas envoyer de SMS personnels.

## État
Version locale initiale : application, entraînement, tests, Dockerfile et CI de base.
SonarQube Cloud, registre, déploiement Terraform/Kubernetes, DVC/MLflow et monitoring restent à intégrer.

## Démarrage Windows (PowerShell)

Prérequis : Python 3.12. Depuis le dossier contenant ce README :

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m ml.download_data
.\.venv\Scripts\python.exe -m ml.train
.\.venv\Scripts\python.exe -m pytest tests/test_preprocessing.py tests/test_api.py -v --cov=app --cov=ml.preprocessing --cov-report=term
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Ouvrir http://127.0.0.1:8000. Swagger : http://127.0.0.1:8000/docs.

## Source des données

Almeida, T. et Hidalgo, J. (2011). SMS Spam Collection [Dataset].
UCI Machine Learning Repository. https://doi.org/10.24432/C5CC84.
Licence CC BY 4.0. https://archive.ics.uci.edu/dataset/228/sms+spam+collection
Le script télécharge les messages directement, sans les committer dans Git.

Les doublons sont éliminés avant une séparation stratifiée reproductible (70% train, 15% validation, 15% test).
D1 contient 80% du pool d'entraînement, D2 contiendra tout le pool.
Le test est réservé à l'évaluation ; les futurs candidats devront être sélectionnés sur la validation.
Le modèle complet est sérialisé avec le vectoriseur. Le SHA256 des données, la durée, la latence et la mémoire RSS observée sont inscrits dans les métadonnées.
RSS = mémoire du processus Python, pas uniquement du modèle. Les résultats varient selon le matériel.

## API
- GET /health : disponibilité et version.
- GET /model-card : métadonnées de l'artefact chargé.
- POST /predict : JSON {"text": "Congratulations! You won a free prize!"}.
- Texte vide, incompatible ou trop long : HTTP 422.

## Test navigateur (PowerShell)
Laisser Uvicorn tourner dans un premier terminal, ouvrir un second terminal dans le même dossier :

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
$env:RUN_E2E="1"
.\.venv\Scripts\python.exe -m pytest tests/test_e2e.py -v
Remove-Item Env:RUN_E2E
```

## Docker local
Entraîner le modèle avant de construire l'image (fichier artifacts/model.joblib nécessaire).
```powershell
docker build -t spamguard-ai:v1 .
docker run --rm --name spamguard-ai -p 8000:8000 spamguard-ai:v1
```

Arrêter le serveur Uvicorn local avant Docker si le port 8000 est déjà utilisé.

## Captures
Consulter docs/captures.md pour les preuves de la première étape.
