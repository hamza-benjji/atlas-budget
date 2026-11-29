# 📊 Atlas Industrie : budget contre réalisé

Application web de **contrôle de gestion** qui analyse les écarts entre le budget et le réalisé d'une PME industrielle fictive.

👉 **Essayer l'application : [atlas-budget-hb.streamlit.app](https://atlas-budget-hb.streamlit.app)**

> Données fictives, générées pour la démonstration.

---

## La question de départ

En 2025, le budget prévoyait un résultat de **3,82 M MAD**. Le réalisé atteint **2,62 M MAD**, soit **−31 %**.
D'où vient l'écart ?

L'application répond en quelques secondes :

- **−588 k MAD** sur les achats consommés (hausse du prix des matières premières à partir d'avril) ;
- **−476 k MAD** sur le chiffre d'affaires (été plus faible que prévu) ;
- un résultat **négatif en juillet et en août 2025**.

## Fonctionnalités

| Section | Ce qu'elle montre |
| --- | --- |
| Chiffres clés | CA, charges, résultat et taux de marge, comparés au budget |
| Graphique en cascade | Le passage du résultat budgété au résultat réalisé, catégorie par catégorie (ordre du compte de produits et charges) |
| Résultat mensuel | Budget et réalisé mois par mois |
| Détail par compte | Écart en MAD et en %, avec un **seuil de signification** : un écart est analysé au-delà de 1 % du budget ou de 50 000 MAD |
| Zoom sur un compte | Budget et réalisé mensuels d'un compte au choix |
| Filtres | Année, centres de coût et mois, avec rappel des filtres actifs sous chaque graphique |

L'application est utilisable sur ordinateur comme sur téléphone.

## Les données

Une PME industrielle fictive, **Atlas Industrie**, sur 2024 et 2025 :

- **12 comptes** inspirés du plan comptable marocain (classes 6 et 7) ;
- **4 centres de coût** : Production, Commercial, Logistique, Administration ;
- un **budget** et un **réalisé** mensuels par centre et par compte.

Les données sont générées par le script `data/generer_donnees.py`, avec une saisonnalité (ralentissement en été) et des écarts réalistes : hausse du prix des matières, été plus faible, pannes de machines.

## Structure du projet

```
atlas-budget/
├── app.py                  # l'application
├── requirements.txt        # les bibliothèques Python nécessaires
├── .streamlit/
│   └── config.toml         # le thème (couleurs)
└── data/
    ├── comptes.csv         # plan de comptes
    ├── centres.csv         # centres de coût
    ├── budget.csv          # budget mensuel
    ├── reel.csv            # réalisé mensuel
    └── generer_donnees.py  # script de génération des données
```

## Outils

Python (pandas) · Streamlit · Altair · GitHub · Streamlit Community Cloud

## Lancer l'application sur son ordinateur

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Auteur

**Hamza BENJJI**, comptable, titulaire d'un master en contrôle de gestion et système d'information.
