"""Référentiel du Groupe Démo élargi (fictif) : sociétés, plan de comptes groupe, correspondance des comptes de la
filiale britannique, tiers, règles de classement des factures. Les spécifications (docs/04) renvoient ici.
"""
from datetime import date

PERIODE = "2026-11"
DATE_ACQUISITION = date(2026, 10, 1)   # rachat de la filiale britannique
DATE_CLOTURE = date(2026, 11, 30)

# code : (raison sociale, identifiant, pays, devise). SIREN fictifs (clé de Luhn valide) ; numéro Companies House fictif.
SOCIETES = {
    "M": ("Démo Distribution", "000000018", "FR", "EUR"),
    "A": ("Démo Logistique", "000000026", "FR", "EUR"),
    "B": ("Démo Services", "000000034", "FR", "EUR"),
    "U": ("Démo Freight Ltd", "00000001", "GB", "GBP"),
}
SOCIETES_FR = [c for c, s in SOCIETES.items() if s[2] == "FR"]

# Plan de comptes groupe (PCG) : celui du projet 32, plus les comptes que la filiale britannique rend nécessaires
# (marqués « nouveau » : décisions D3 et D4 du journal de décisions).
PLAN_GROUPE = {
    "101300": ("Capital souscrit appelé versé", "BP Capitaux propres"),
    "106800": ("Autres réserves", "BP Capitaux propres"),
    "107000": ("Écart de conversion (filiales étrangères)", "BP Capitaux propres"),           # nouveau
    "164000": ("Emprunts auprès des établissements de crédit", "BP Emprunts"),
    "168100": ("Emprunt groupe", "BP Emprunts"),
    "215400": ("Matériel industriel", "BA Immobilisations"),
    "218200": ("Matériel de transport", "BA Immobilisations"),
    "261100": ("Titres de participation Démo Logistique", "BA Immobilisations"),
    "261200": ("Titres de participation Démo Services", "BA Immobilisations"),
    "261300": ("Titres de participation Démo Freight Ltd", "BA Immobilisations"),             # nouveau
    "274100": ("Prêt groupe", "BA Immobilisations"),
    "281540": ("Amortissements du matériel industriel", "BA Immobilisations"),
    "281820": ("Amortissements du matériel de transport", "BA Immobilisations"),
    "401000": ("Fournisseurs", "BP Dettes fournisseurs"),
    "411000": ("Clients", "BA Créances clients"),
    "421000": ("Personnel, rémunérations dues", "BP Dettes fiscales et sociales"),
    "431000": ("Sécurité sociale", "BP Dettes fiscales et sociales"),
    "442100": ("Prélèvement à la source (impôt sur le revenu)", "BP Dettes fiscales et sociales"),  # nouveau
    "445510": ("TVA à décaisser", "BP Dettes fiscales et sociales"),
    "445660": ("TVA déductible sur biens et services", "BA Autres créances"),
    "445710": ("TVA collectée", "BP Dettes fiscales et sociales"),
    "512000": ("Banque", "BA Trésorerie"),
    "606100": ("Fournitures non stockables (énergie, carburant)", "CR Charges externes"),     # nouveau
    "607000": ("Achats de marchandises", "CR Achats consommés"),
    "611000": ("Sous-traitance générale", "CR Charges externes"),                           # nouveau
    "613200": ("Locations immobilières", "CR Charges externes"),
    "615000": ("Entretien et réparations", "CR Charges externes"),
    "622600": ("Frais de siège groupe", "CR Charges externes"),
    "624100": ("Transports groupe", "CR Charges externes"),
    "624200": ("Transports sur ventes", "CR Charges externes"),
    "625100": ("Voyages et déplacements", "CR Charges externes"),
    "626000": ("Frais postaux et de télécommunications", "CR Charges externes"),
    "627000": ("Services bancaires", "CR Charges externes"),
    "641000": ("Rémunérations du personnel", "CR Charges de personnel"),
    "645000": ("Charges de sécurité sociale", "CR Charges de personnel"),
    "661100": ("Intérêts emprunt groupe", "CR Résultat financier"),
    "661160": ("Intérêts des emprunts bancaires", "CR Résultat financier"),
    "681120": ("Dotations aux amortissements", "CR Dotations aux amortissements"),
    "706000": ("Prestations de services", "CR Chiffre d'affaires"),
    "706200": ("Prestations de transport groupe", "CR Chiffre d'affaires"),
    "706410": ("Frais de siège refacturés à Démo Logistique", "CR Chiffre d'affaires"),
    "706420": ("Frais de siège refacturés à Démo Services", "CR Chiffre d'affaires"),
    "706430": ("Frais de siège refacturés à Démo Freight Ltd", "CR Chiffre d'affaires"),    # nouveau
    "707000": ("Ventes de marchandises", "CR Chiffre d'affaires"),
    "762100": ("Intérêts prêt groupe", "CR Résultat financier"),
}

# Plan de la filiale britannique (codes « nominal » à quatre chiffres, à la manière des logiciels comptables
# britanniques). Nature : BS (bilan), PL (résultat), EQ (capitaux propres, convertis au taux historique).
PLAN_UK = {
    "0050": ("Motor vehicles - cost", "BS"),
    "0051": ("Motor vehicles - depreciation", "BS"),
    "1100": ("Trade debtors", "BS"),
    "1103": ("Amounts owed by group undertakings", "BS"),
    "1200": ("Bank current account", "BS"),
    "2100": ("Trade creditors", "BS"),
    "2105": ("Amounts owed to group undertakings", "BS"),
    "2200": ("Sales tax control (output VAT)", "BS"),
    "2201": ("Purchase tax control (input VAT)", "BS"),
    "2210": ("PAYE and National Insurance", "BS"),
    "2220": ("Net wages control", "BS"),
    "3000": ("Ordinary shares", "EQ"),
    "3200": ("Retained earnings at acquisition", "EQ"),
    "4000": ("Freight sales - UK customers", "PL"),
    "4010": ("Freight sales - group (Démo Logistique)", "PL"),
    "5000": ("Subcontracted haulage", "PL"),
    "7000": ("Gross wages", "PL"),
    "7006": ("Employer's National Insurance", "PL"),
    "7100": ("Rent", "PL"),
    "7300": ("Fuel and oil", "PL"),
    "7400": ("Travelling", "PL"),
    "7502": ("Telephone", "PL"),
    "7505": ("Software subscriptions", "PL"),   # créé par l'équipe britannique en novembre : pas dans la table
    "7900": ("Bank charges", "PL"),
    "8000": ("Depreciation", "PL"),
    "8100": ("Management fee - group", "PL"),
}

# Spécification RG1 : table de correspondance compte britannique -> compte groupe (+ société partenaire intragroupe).
# 7505 est volontairement absent : le contrôle C1 doit le trouver.
CORRESPONDANCE_UK = {
    "0050": ("218200", None), "0051": ("281820", None), "1100": ("411000", None), "1103": ("411000", "A"),
    "1200": ("512000", None), "2100": ("401000", None), "2105": ("401000", "M"), "2200": ("445710", None),
    "2201": ("445660", None), "2210": ("442100", None), "2220": ("421000", None), "3000": ("101300", None),
    "3200": ("106800", None), "4000": ("706000", None), "4010": ("706200", "A"), "5000": ("611000", None),
    "7000": ("641000", None), "7006": ("645000", None), "7100": ("613200", None), "7300": ("606100", None),
    "7400": ("625100", None), "7502": ("626000", None), "7900": ("627000", None), "8000": ("681120", None),
    "8100": ("622600", "M"),
}

TOLERANCE_EUR = 1.00


def cle_tva_fr(siren: str) -> str:
    """Numéro de TVA intracommunautaire français : FR + clé (12 + 3 × (SIREN mod 97)) mod 97 + SIREN."""
    return f"FR{(12 + 3 * (int(siren) % 97)) % 97:02d}{siren}"


def siren_valide(siren) -> bool:
    """SIREN : 9 chiffres et clé de Luhn."""
    if not isinstance(siren, str) or len(siren) != 9 or not siren.isdigit():
        return False
    total = 0
    for i, c in enumerate(reversed(siren)):
        d = int(c) * (2 if i % 2 else 1)
        total += d - 9 if d > 9 else d
    return total % 10 == 0


def siren_fictif(n: int) -> str:
    """n-ième SIREN fictif valide de la forme 00000xxxC (C = clé de Luhn)."""
    base = f"{n:08d}"
    for c in "0123456789":
        if siren_valide(base + c):
            return base + c
    raise ValueError(n)
