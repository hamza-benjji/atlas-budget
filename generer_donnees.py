"""
P4 - Génération des données fictives d'Atlas Industrie (société inventée).
Crée 4 fichiers CSV : comptes, centres, budget, reel (réalisé), pour 2024 et 2025.
Montants en dirhams (MAD).
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)  # graine fixe : on obtient toujours les mêmes données

# 1) Plan de comptes simplifié (inspiré du plan comptable marocain)
comptes = pd.DataFrame([
    ("7121", "Ventes de biens produits",           "Produit", "Chiffre d'affaires"),
    ("7124", "Ventes de services",                 "Produit", "Chiffre d'affaires"),
    ("6121", "Achats de matières premières",       "Charge",  "Achats consommés"),
    ("6125", "Achats non stockés (eau, électricité)", "Charge", "Achats consommés"),
    ("6131", "Locations et charges locatives",     "Charge",  "Charges externes"),
    ("6133", "Entretien et réparations",           "Charge",  "Charges externes"),
    ("6142", "Transports",                         "Charge",  "Charges externes"),
    ("6144", "Publicité",                          "Charge",  "Charges externes"),
    ("6145", "Frais postaux et télécommunications", "Charge", "Charges externes"),
    ("6171", "Rémunérations du personnel",         "Charge",  "Charges de personnel"),
    ("6174", "Charges sociales",                   "Charge",  "Charges de personnel"),
    ("6193", "Dotations aux amortissements",       "Charge",  "Amortissements"),
], columns=["code_compte", "libelle_compte", "type", "categorie"])

# 2) Centres de coût
centres = pd.DataFrame([
    ("PROD", "Production"),
    ("COM",  "Commercial"),
    ("LOG",  "Logistique"),
    ("ADM",  "Administration"),
], columns=["code_centre", "libelle_centre"])

# 3) Budget annuel de base (MAD par mois) : quel compte dans quel centre
base = {
    ("7121", "COM"): 1_800_000, ("7124", "COM"): 150_000,
    ("6121", "PROD"): 720_000,  ("6125", "PROD"): 95_000,
    ("6133", "PROD"): 40_000,   ("6131", "ADM"): 60_000,
    ("6142", "LOG"): 85_000,    ("6144", "COM"): 35_000,
    ("6145", "ADM"): 12_000,
    ("6171", "PROD"): 210_000,  ("6171", "COM"): 70_000,
    ("6171", "LOG"): 45_000,    ("6171", "ADM"): 90_000,
    ("6174", "PROD"): 45_000,   ("6174", "COM"): 15_000,
    ("6174", "LOG"): 10_000,    ("6174", "ADM"): 19_000,
    ("6193", "PROD"): 80_000,   ("6193", "ADM"): 10_000,
}

# Saisonnalité : le BTP ralentit en été et pendant le ramadan (mars-avril environ)
saison = {1: 0.95, 2: 1.00, 3: 0.90, 4: 0.92, 5: 1.05, 6: 1.08,
          7: 0.85, 8: 0.75, 9: 1.05, 10: 1.10, 11: 1.12, 12: 1.13}
# Comptes qui suivent l'activité (les autres sont des charges fixes)
variables = {"7121", "7124", "6121", "6125", "6142"}

mois = pd.date_range("2024-01-01", "2025-12-01", freq="MS")
lignes_budget, lignes_reel = [], []

for m in mois:
    croissance = 1.06 if m.year == 2025 else 1.0  # budget 2025 : +6 %
    for (compte, centre), montant in base.items():
        coef = saison[m.month] if compte in variables else 1.0
        budget = montant * croissance * coef

        # Réalisé = budget + un écart aléatoire réaliste
        ecart = rng.normal(0, 0.06)                  # écart habituel de ± 6 %
        if compte == "6121" and m.year == 2025 and m.month >= 4:
            ecart += 0.09                            # hausse du prix des matières en 2025
        if compte == "7121" and m.year == 2025 and m.month in (7, 8):
            ecart -= 0.12                            # été 2025 plus faible que prévu
        if compte == "6133" and rng.random() < 0.1:
            ecart += 0.6                             # panne de machine imprévue
        reel = budget * (1 + ecart)

        lignes_budget.append((m.date(), centre, compte, round(budget, 2)))
        lignes_reel.append((m.date(), centre, compte, round(reel, 2)))

cols = ["mois", "code_centre", "code_compte", "montant"]
budget = pd.DataFrame(lignes_budget, columns=cols)
reel = pd.DataFrame(lignes_reel, columns=cols)

comptes.to_csv("comptes.csv", index=False)
centres.to_csv("centres.csv", index=False)
budget.to_csv("budget.csv", index=False)
reel.to_csv("reel.csv", index=False)
print("Fichiers créés :", len(budget), "lignes de budget,", len(reel), "lignes de réalisé")
