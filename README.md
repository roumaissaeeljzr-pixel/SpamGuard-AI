# SpamGuard AI — DevOps & MLOps

Application intelligente de classification des SMS en anglais
(spam/ham) utilisant TF-IDF et la régression logistique.

## Technologies

- FastAPI, Scikit-learn
- Git, GitHub Actions, Pytest, Playwright
- SonarQube Cloud
- Docker et GHCR
- Azure, Terraform, Kubernetes K3s
- DVC et MLflow
- Prometheus et Blackbox Exporter

## Résultats des modèles

| Métrique | v1 / D1 | v2 / D2 |
|---|---:|---:|
| Données d'entraînement | 2888 | 3611 |
| Accuracy validation | 97.67% | 97.67% |
| F1 macro validation | 94.83% | 94.83% |
| Accuracy test | 98.32% | 98.58% |
| F1 macro test | 96.19% | 96.74% |
| Précision spam test | 91.92% | 93.81% |
| Rappel spam test | 94.79% | 94.79% |

Source : UCI SMS Spam Collection, DOI 10.24432/C5CC84.
Licence CC BY 4.0.

Les deux modèles utilisent les mêmes jeux de validation et de test.

## Installation et lancement local

    pip install -r requirements-dev.txt
    python -m ml.download_data
    python -m ml.prepare_data
    python -m ml.train --version v2 --dataset D2 --config C1 --track-mlflow
    python -m uvicorn app.main:app --port 8000

Application locale : http://127.0.0.1:8000

## API

- GET /health : disponibilité et version
- GET /model-card : métadonnées du modèle
- POST /predict : classification des messages

## DevOps

Pipeline CI/CD avec tests automatiques, Quality Gate SonarQube,
publication Docker et déploiement Azure via OIDC.

Infrastructure provisionnée avec Terraform.
Kubernetes utilise deux réplicas, des probes et RollingUpdate.
Self-healing, rollback et restauration validés.

## MLOps

DVC : versionnement et vérification des données D1 et D2.
Le stockage distant est configuré localement dans Azure Cloud Shell.
MLflow : suivi des expériences, paramètres, métriques et artefacts.
Les métadonnées sont intégrées au modèle déployé.
Les expériences CI sont sauvegardées dans GitHub Actions.

## Monitoring

Prometheus et Blackbox Exporter vérifient /health et /predict
toutes les 15 secondes.

Résultats observés le 26 décembre 2026 :

- 10/10 sondes réussies pour chaque endpoint
- Disponibilité observée : 100%
- Latence interne moyenne health : 9.84 ms
- Latence interne moyenne predict : 5.66 ms
- Aucune alerte active

Configuration : k8s/monitoring.yaml

## Limites

Projet pédagogique sur un cluster à noeud unique.
Ne pas envoyer de SMS personnels sur le service HTTP public.
Les alertes Prometheus ne disposent pas de notifications externes.
Les performances mesurées dépendent de l'environnement.

## Continuous Training

Le modèle v3 utilise D2 et la configuration C2.

Le candidat expérimental v4/C3 a été rejeté automatiquement :
- F1 macro validation : 73,83 %.
- Seuil minimal : 94 %.
- Modèle v3 conservé en production.

Les modifications documentaires ne déclenchent pas
de réentraînement ni de redéploiement.

## Validation finale des bonus

### Continuous Training

- Scenario A : v1/D1 vers v2/D2 avec configuration C1.
- Scenario B : v2/C1 vers v3/C2 avec D2 inchange.
- Recuperation DVC depuis Azure Blob via OIDC.
- Candidat v4/C3 refuse automatiquement par le seuil F1 macro.
- Modele final : v3/D2/C2.
- Accuracy test : 98,58 %.
- F1 macro test : 96,74 %.

### Observabilite

Prometheus surveille les deux replicas sur un port interne.
Grafana affiche les volumes, latences P95, erreurs HTTP,
disponibilite, replicas actifs et alertes.

Le test de 12 requetes invalides HTTP 422 a declenche
SpamGuardRejectedInputs, puis confirme son retour a inactive.

Configuration versionnee :
- k8s/monitoring.yaml
- k8s/grafana.yaml

Grafana est accessible par tunnel temporaire.
Aucun contenu de SMS n'est enregistre dans les metriques.

Les modifications du README seules ne necessitent
ni reentrainement, ni publication Docker, ni deploiement.
