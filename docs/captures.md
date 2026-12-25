# Preuves à prendre — première version locale

Conserver les captures dans un dossier séparé `captures` (ne pas publier de secrets ni de messages personnels).

| Nom de capture | Action | Résultat attendu | Rapport |
|---|---|---|---|
| 01_dataset.png | Télécharger le dataset | Chemin et taille du fichier | Données |
| 02_entrainement_v1.png | Exécuter ml.train | Métriques, durée d'entraînement, latence, mémoire, version v1 | Modèle |
| 03_tests.png | Exécuter pytest avec couverture | Tests réussis, couverture affichée | Qualité |
| 04_spam.png | Ouvrir l'application, exemple spam | Prédiction affichée avec URL et v1 | Application |
| 05_invalide.png | Vider le message, analyser | Erreur HTTP 422 expliquée | Validation |
| 06_recuperation.png | Exemple légitime après l'erreur | Nouvelle prédiction réussie | Robustesse |
| 07_api.png | Swagger POST /predict, requête valide | HTTP 200, classe et version | API |
| 08_api_erreur.png | Swagger POST /predict, {"text":""} | HTTP 422 avec détail | API |
| 09_health.png | Ouvrir /health | status ok et model_version v1 | API |
| 10_model_card.png | Ouvrir /model-card | Version et métadonnées correspondantes | Traçabilité |
| 11_e2e.png | Exécuter le test navigateur | Test réussi | Qualité |

Les résultats locaux ne remplacent pas les captures demandées après déploiement cloud.
