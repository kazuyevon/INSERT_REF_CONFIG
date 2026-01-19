# Script de Mise à Jour des Références Produit (Brancher Configs)

Ce script automatisé permet de brancher/mettre à jour les références de configuration produit pour les brochures dans le système de l'Imprimerie Européenne. Il traite les configurations listées dans un fichier CSV séépcifiquement pour l'atelier 14 (ID 11).

## Problématique Métier

Bien qu'il soit possible d'insérer ou de modifier les références de configuration via le Back Office, cette opération doit être réalisée manuellement, élément par élément. Cette contrainte rend la tâche extrêmement fastidieuse et chronophage lors du traitement de gros volumes.

Ce script a été conçu pour pallier ce problème en automatisant le branchement des configurations en masse, offrant ainsi un gain de temps considérable.

## Fonctionnalités techniques

- **Authentification Sécurisée** : Connexion via token gérée par le module `login_ing`.
- **Traitement par Lots (Batch)** : Ingestion d'une liste d'IDs via fichier CSV pour un traitement en masse.
- **Ciblage Précis** : Filtrage intelligent des configurations (Uniquement Imprimante ID 11 / Atelier 14, vérification des patterns de référence "PQB").
- **Transformation de Données** : Algorithme de parsing et de reconstruction des chaînes de références (gestion dynamique des formats et codes produits).
- **Intégration API REST** :
    - `GET` : Récupération des détails de configuration existants.
    - `PUT` : Injection des nouvelles références modifiées.
- **Robustesse** : Gestion des erreurs de connexion et validation des réponses API.

## Prérequis

- **Python 3.x**
- Les paquets Python suivants :
  - `requests`
- Le module local `login_ing.py` (pour l'authentification).
- Un fichier CSV nommé `conf_a_branche.csv` contenant les IDs des configurations produit à traiter (la première colonne).

## Installation des dépendances

Si nécessaire, installez la bibliothèque `requests` :

```bash
pip install requests
```

## Fonctionnement

1. **Authentification** : Le script se connecte via la fonction `get_login()` du module imported `login_ing`.
2. **Lecture des données** : Il lit les IDs de produits depuis le fichier `conf_a_branche.csv`.
3. **Analyse et Branchement** :
   - Pour chaque ID produit, le script interroge l'API pour obtenir la configuration actuelle.
   - Il parcourt les configurations d'imprimantes associées.
   - Si une imprimante a l'ID `11`, il analyse la référence pour détecter les configurations à brancher (détecté par le préfixe "PQB" et la chaîne spécifique "ZBR...25UU").
   - Il détermine la nouvelle référence correcte en fonction de sous-chaînes existantes (ex: "13 4G", "17 4M", "R7 04", etc.).
   - La référence est reconstruite pour assurer le bon branchement dans le système.
4. **Mise à jour (API)** : Si des modifications sont identifiées, une requête `PUT` est envoyée à l'API pour mettre à jour la configuration du produit.

## Utilisation

Placez-vous dans le répertoire du script, assurez-vous que `conf_a_branche.csv` est présent, puis lancez :

```bash
python insert_ref_config_op_bro.py
```

Le script affichera la progression et les mises à jour effectuées dans la console.
