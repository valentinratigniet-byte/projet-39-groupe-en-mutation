"""Génère les données fictives du projet, au format des sources réelles, et le catalogue des anomalies injectées.

- filiale britannique : balances (trial balances) en GBP au 1/10 (rachat), 31/10 et 30/11/2026 ;
- intragroupe : factures de Démo Freight Ltd à Démo Logistique, extrait du grand livre de Démo Logistique au
  format FEC (avec Montantdevise / Idevise), frais de siège facturés par Démo Distribution ;
- factures émises en novembre 2026 par les trois sociétés françaises, avec les champs que la réforme rend
  obligatoires, et les factures reçues de l'étranger.
Seuls les taux de change sont réels (BCE). Relancer redonne exactement les mêmes fichiers (graine fixe).
"""
import csv
import random
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

from groupe.referentiel import PLAN_UK, SOCIETES, cle_tva_fr, siren_fictif
from groupe.taux import taux_du_jour

RACINE = Path(__file__).parents[1]
DONNEES = RACINE / "data"
TAUX_BUDGET_UK = 0.85  # pratique de la filiale : un taux fixe pour l'année (constat de l'état des lieux)


def ecrire(chemin: Path, colonnes, lignes):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(colonnes)
        w.writerows(lignes)


def jours_ouvres(annee, mois):
    d = date(annee, mois, 1)
    while d.month == mois:
        if d.weekday() < 5:
            yield d
        d += timedelta(days=1)


# --- Filiale britannique ---------------------------------------------------------------------------------------

def ecritures_uk(rng):
    """Écritures de la filiale (GBP) : bilan d'ouverture au rachat, puis octobre et novembre. Retourne aussi
    les factures intragroupe émises vers Démo Logistique et les frais de siège reçus de Démo Distribution."""
    e = []  # (date, code, débit, crédit, libellé)

    def ec(d, lignes, lib):
        assert round(sum(x[1] for x in lignes) - sum(x[2] for x in lignes), 2) == 0, lib
        e.extend((d, c, round(db, 2), round(cr, 2), lib) for c, db, cr in lignes)

    ouverture = {"0050": 1_200_000, "0051": -420_000, "1100": 210_000, "1200": 145_000, "2100": -118_000,
                 "2200": -36_000, "2201": 14_000, "2210": -12_000, "3000": -100_000}
    ouverture["3200"] = -sum(ouverture.values())
    ec(date(2026, 10, 1), [(c, max(v, 0), max(-v, 0)) for c, v in ouverture.items()], "Opening balance at acquisition")

    factures_groupe, frais_siege = [], []
    paye_a_payer = 12_000
    for mois, n_groupe in ((10, 4), (11, 6)):
        fin = max(jours_ouvres(2026, mois))
        ventes = round(rng.uniform(175_000, 195_000), 2)
        ec(fin, [("1100", ventes * 1.2, 0), ("4000", 0, ventes), ("2200", 0, ventes * 0.2)], "UK freight sales")
        jours = sorted(rng.sample(list(jours_ouvres(2026, mois)), n_groupe - 1)) + [fin]
        for i, d in enumerate(jours, 1):
            ht = round(rng.uniform(8_000, 12_500), 2)
            ref = f"INV-U-{mois:02d}{i:02d}"
            factures_groupe.append((ref, d, ht))
            ec(d, [("1103", ht, 0), ("4010", 0, ht)], f"{ref} Démo Logistique")  # hors champ de la TVA britannique
            if mois == 10:  # Démo Logistique paie ses factures d'octobre dans le mois
                ec(d + timedelta(days=1), [("1200", ht, 0), ("1103", 0, ht)], f"{ref} received")
        sous_traitance = round(rng.uniform(90_000, 100_000), 2)
        ec(fin, [("5000", sous_traitance, 0), ("2201", sous_traitance * 0.2, 0), ("2100", 0, sous_traitance * 1.2)],
           "Subcontracted haulage")
        carburant = round(rng.uniform(20_000, 24_000), 2)
        ec(fin, [("7300", carburant, 0), ("2201", carburant * 0.2, 0), ("2100", 0, carburant * 1.2)], "Fuel")
        ec(date(2026, mois, 2), [("7100", 9_000, 0), ("2201", 1_800, 0), ("1200", 0, 10_800)], "Rent")
        brut, ni = 48_000.0, 6_100.0
        ec(fin, [("7000", brut, 0), ("2220", 0, brut * 0.78), ("2210", 0, brut * 0.22)], "Payroll")
        ec(fin, [("7006", ni, 0), ("2210", 0, ni)], "Employer's NI")
        ec(fin, [("2220", brut * 0.78, 0), ("1200", 0, brut * 0.78)], "Net wages paid")
        ec(date(2026, mois, 19), [("2210", paye_a_payer, 0), ("1200", 0, paye_a_payer)], "PAYE paid to HMRC")
        paye_a_payer = brut * 0.22 + ni
        frais = [("7400", 1_850, 0), ("7502", 640, 0), ("2201", 128, 0), ("7900", 410, 0)]
        ec(fin, frais + [("1200", 0, sum(x[1] for x in frais))], "Travel, telephone, bank charges")
        if mois == 11:
            ec(fin, [("7505", 1_240, 0), ("1200", 0, 1_240)], "Software subscriptions")
        ec(fin, [("8000", 10_000, 0), ("0051", 0, 10_000)], "Depreciation")
        encaisse = round(ventes * 1.2 * 0.95, 2)
        ec(fin, [("1200", encaisse, 0), ("1100", 0, encaisse)], "Customer receipts")
        regle = round((sous_traitance + carburant) * 1.2 * 0.9, 2)
        ec(fin, [("2100", regle, 0), ("1200", 0, regle)], "Supplier payments")
        # Frais de siège facturés en EUR par Démo Distribution ; la filiale les enregistre au taux budget.
        ref = f"FS-M-2026{mois:02d}"
        d = date(2026, mois, 2)
        gbp = round(5_000 * TAUX_BUDGET_UK, 2)
        frais_siege.append((ref, d, 5_000.00, gbp))
        ec(d, [("8100", gbp, 0), ("2105", 0, gbp)], f"{ref} management fee")
        if mois == 11:  # les frais d'octobre sont réglés en novembre, au taux budget également
            ec(date(2026, 11, 10), [("2105", round(5_000 * TAUX_BUDGET_UK, 2), 0),
                                    ("1200", 0, round(5_000 * TAUX_BUDGET_UK, 2))], "FS-M-202610 paid")
    return e, factures_groupe, frais_siege


def balance(ecritures, jusquau):
    soldes = defaultdict(float)
    for d, c, db, cr, _ in ecritures:
        if d <= jusquau:
            soldes[c] += db - cr
    return [(c, PLAN_UK[c][0], f"{max(v, 0):.2f}", f"{max(-v, 0):.2f}")
            for c, v in sorted(soldes.items()) if round(v, 2) != 0]


# --- Factures émises par les sociétés françaises ---------------------------------------------------------------

def tiers(rng):
    """Clients fictifs : entreprises françaises (SIREN valides), entités publiques, particuliers, clients étrangers."""
    t = [(f"CL{n:03d}", f"Client Démo {n:03d}", "entreprise", "FR", siren_fictif(100 + n)) for n in range(1, 61)]
    t += [(f"PU{n:02d}", f"Commune Démo {n:02d}", "public", "FR", siren_fictif(900 + n)) for n in range(1, 4)]
    t += [("UK01", "Harbour Retail Ltd", "entreprise", "GB", ""), ("UK02", "Kent Wholesale Ltd", "entreprise", "GB", ""),
          ("BE01", "Démo Benelux SA", "entreprise", "BE", "")]
    return t


def factures_emises(rng):
    clients = tiers(rng)
    fr = [c for c in clients if c[2] == "entreprise" and c[3] == "FR"]
    publics = [c for c in clients if c[2] == "public"]
    lignes, catalogue = [], []
    jours = list(jours_ouvres(2026, 11))

    def ajouter(soc, n, d, client, categorie, ht, canal, intragroupe="", livraison_diff=False, mention_livraison=True,
                option_debits=False, taux_tva=0.20):
        num = f"{soc}-2611-{n:04d}"
        nom, typ, pays, siren = client[1], client[2], client[3], client[4]
        tva_client = cle_tva_fr(siren) if pays == "FR" and siren and typ == "entreprise" else ""
        tva = round(ht * taux_tva, 2) if pays == "FR" else 0.0
        lignes.append([num, soc, d.isoformat(), client[0], nom, typ, pays, siren, tva_client, categorie,
                       int(option_debits), int(livraison_diff), int(livraison_diff and mention_livraison),
                       f"{ht:.2f}", f"{tva:.2f}", "EUR", canal, intragroupe])
        return lignes[-1]

    # M : négoce de marchandises (livraisons de biens), une partie livrée ailleurs qu'à l'adresse de facturation.
    n = 0
    for _ in range(110):
        n += 1
        c = rng.choice(fr)
        ajouter("M", n, rng.choice(jours), c, "LB", round(rng.uniform(400, 9_000), 2),
                rng.choice(["pdf_mail"] * 6 + ["edi"] * 3 + ["papier"]), livraison_diff=rng.random() < 0.25)
    for p in publics:
        n += 1
        ajouter("M", n, rng.choice(jours), p, "LB", round(rng.uniform(1_000, 6_000), 2), "portail_public")
    for c in clients[-3:-1]:  # export vers le Royaume-Uni
        n += 1
        ajouter("M", n, rng.choice(jours), c, "LB", round(rng.uniform(5_000, 15_000), 2), "pdf_mail")
    for d in jours:  # ventes au comptoir à des particuliers, un total par jour (tickets de caisse)
        n += 1
        ajouter("M", n, d, ("PART", "Particuliers (ventes au comptoir)", "particulier", "FR", ""), "LB",
                round(rng.uniform(600, 2_400), 2), "caisse")
    for soc_cible, montant in (("A", 3_200.0), ("B", 2_100.0)):  # frais de siège : intragroupe France
        n += 1
        ajouter("M", n, date(2026, 11, 2), (f"GRP{soc_cible}", SOCIETES[soc_cible][0], "entreprise", "FR",
                                            SOCIETES[soc_cible][1]), "PS", montant, "pdf_mail", soc_cible)
    n += 1
    ajouter("M", n, date(2026, 11, 2), ("GRPU", SOCIETES["U"][0], "entreprise", "GB", ""), "PS", 5_000.0,
            "pdf_mail", "U")

    # A : prestations de transport (TVA exigible à l'encaissement : pas d'option pour les débits).
    n = 0
    for _ in range(75):
        n += 1
        ajouter("A", n, rng.choice(jours), rng.choice(fr), "PS", round(rng.uniform(300, 4_500), 2),
                rng.choice(["pdf_mail"] * 7 + ["edi"] * 2 + ["papier"]))
    n += 1
    ajouter("A", n, rng.choice(jours), publics[0], "PS", 2_750.0, "portail_public")
    n += 1
    ajouter("A", n, rng.choice(jours), clients[-1], "PS", 6_400.0, "pdf_mail")  # client belge
    n += 1
    ajouter("A", n, date(2026, 11, 27), ("GRPM", SOCIETES["M"][0], "entreprise", "FR", SOCIETES["M"][1]), "PS",
            18_600.0, "pdf_mail", "M")

    # B : services, a opté pour le paiement de la TVA d'après les débits (mention obligatoire).
    n = 0
    for _ in range(55):
        n += 1
        ajouter("B", n, rng.choice(jours), rng.choice(fr), rng.choice(["PS"] * 9 + ["LBPS"]),
                round(rng.uniform(500, 7_000), 2), rng.choice(["pdf_mail"] * 8 + ["papier"] * 2), option_debits=True)

    # --- anomalies injectées (catalogue) ---
    def injecter(num, code, champ, valeur, description):
        l = next(x for x in lignes if x[0] == num)
        l[COLONNES_FACTURES.index(champ)] = valeur
        if champ == "client_siren" and valeur:
            l[COLONNES_FACTURES.index("client_tva")] = ""
        catalogue.append([num, code, description])

    domestiques = [l for l in lignes if l[5] == "entreprise" and l[6] == "FR" and not l[17]]
    choix = rng.sample(domestiques, 12)
    for l in choix[:4]:
        injecter(l[0], "F1", "client_siren", "", "SIREN du client absent")
    for l in choix[4:6]:
        faux = l[7][:-1] + str((int(l[7][-1]) + 1) % 10)
        injecter(l[0], "F2", "client_siren", faux, "SIREN du client invalide (clé de Luhn)")
    l = choix[6]
    l[COLONNES_FACTURES.index("client_tva")] = cle_tva_fr(siren_fictif(555))
    catalogue.append([l[0], "F3", "Numéro de TVA du client incohérent avec son SIREN"])
    for l in choix[7:10]:
        injecter(l[0], "F4", "categorie_operation", "", "Catégorie de l'opération absente")
    livrees = [x for x in lignes if x[11] == 1 and x[1] == "M" and x not in choix]
    for l in livrees[:3]:
        injecter(l[0], "F6", "mention_adresse_livraison", 0, "Adresse de livraison différente non mentionnée")
    l = choix[10]  # même facture envoyée deux fois, par deux canaux
    double = list(l)
    double[0] = l[0] + "-BIS"
    double[16] = "edi" if l[16] != "edi" else "pdf_mail"
    lignes.append(double)
    catalogue.append([double[0], "F7", f"Doublon de {l[0]} envoyé par un second canal"])
    # B : le modèle de facture ne porte pas la mention d'option pour les débits sur 5 factures (ancien modèle).
    for l in [x for x in lignes if x[1] == "B" and x not in choix][:5]:
        injecter(l[0], "F5", "option_debits_mentionnee", 0, "Option pour les débits non mentionnée")
    return lignes, catalogue


COLONNES_FACTURES = ["numero", "societe", "date", "client_id", "client_nom", "client_type", "client_pays",
                     "client_siren", "client_tva", "categorie_operation", "option_debits_mentionnee",
                     "livraison_adresse_differente", "mention_adresse_livraison", "montant_ht", "tva", "devise",
                     "canal", "intragroupe"]


def main():
    rng = random.Random(39)
    ecr, factures_groupe, frais_siege = ecritures_uk(rng)
    for jour in (date(2026, 10, 1), date(2026, 10, 31), date(2026, 11, 30)):
        ecrire(DONNEES / "filiale_uk" / f"trial_balance_{jour.isoformat()}.csv",
               ["nominal_code", "name", "debit_gbp", "credit_gbp"], balance(ecr, jour))

    catalogue = [["7505", "C1", "Compte britannique créé en novembre, absent de la table de correspondance"]]
    # Factures intragroupe de U à A (novembre) et comptabilisation chez A (extrait FEC du compte 401000 GRPU).
    nov = [f for f in factures_groupe if f[1].month == 11]
    ecrire(DONNEES / "intragroupe" / "U_factures_vers_A_2026-11.csv", ["invoice_ref", "invoice_date", "amount_gbp"],
           [(r, d.isoformat(), f"{m:.2f}") for r, d, m in nov])
    fec = []
    for i, (ref, d, gbp) in enumerate(nov, 1):
        if ref == nov[-1][0]:  # facture du 30/11 reçue le 3/12 : pas comptabilisée chez A en novembre
            catalogue.append([ref, "C3", "Facture intragroupe non comptabilisée par Démo Logistique (coupure)"])
            continue
        eur = round(gbp / taux_du_jour(d), 2)
        devise = ("GBP", f"{gbp:.2f}")
        if i == 3:  # le montant en devise n'a pas été repris à la saisie
            devise = ("", "")
            catalogue.append([ref, "C4", "Montant en devise absent dans le FEC de Démo Logistique"])
        for compte, aux, db, cr in (("624100", "", eur, 0), ("401000", "GRPU", 0, eur)):
            fec.append(["HA", "Achats", f"HA{i:04d}", d.strftime("%Y%m%d"), compte,
                        "Transports groupe" if compte == "624100" else "Fournisseurs", aux,
                        "Démo Freight Ltd" if aux else "", ref, d.strftime("%Y%m%d"), f"{ref} transport Douvres",
                        f"{db:.2f}".replace(".", ","), f"{cr:.2f}".replace(".", ","), "", "", d.strftime("%Y%m%d"),
                        devise[1].replace(".", ","), devise[0]])
    ecrire(DONNEES / "intragroupe" / "A_FEC_extrait_401000_GRPU_2026-11.csv",
           ["JournalCode", "JournalLib", "EcritureNum", "EcritureDate", "CompteNum", "CompteLib", "CompAuxNum",
            "CompAuxLib", "PieceRef", "PieceDate", "EcritureLib", "Debit", "Credit", "EcritureLet", "DateLet",
            "ValidDate", "Montantdevise", "Idevise"], fec)
    ecrire(DONNEES / "intragroupe" / "M_frais_siege_vers_U_2026-11.csv",
           ["piece", "date", "montant_eur", "comptabilise_par_U_gbp"],
           [(r, d.isoformat(), f"{e:.2f}", f"{g:.2f}") for r, d, e, g in frais_siege if d.month == 11])
    catalogue.append(["FS-M-202611", "C5", "Dette en euros non réévaluée au taux de clôture par la filiale"])

    lignes, cat_factures = factures_emises(rng)
    ecrire(DONNEES / "factures" / "factures_emises_2026-11.csv", COLONNES_FACTURES, lignes)
    ecrire(DONNEES / "factures" / "factures_recues_etranger_2026-11.csv",
           ["numero", "societe", "fournisseur", "fournisseur_pays", "date", "montant", "devise", "intragroupe"],
           [(r, "A", SOCIETES["U"][0], "GB", d.isoformat(), f"{m:.2f}", "GBP", "U") for r, d, m in nov])
    ecrire(DONNEES / "catalogue_anomalies.csv", ["piece", "code", "description"], catalogue + cat_factures)
    print(f"{len(ecr)} écritures britanniques, {len(lignes)} factures émises, {len(catalogue + cat_factures)} anomalies")


if __name__ == "__main__":
    main()
