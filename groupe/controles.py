"""Contrôles et traitements du mois (spécifications docs/06_SPECIFICATIONS.md, règles RG1 à RG9).

Partie A, filiale britannique : correspondance des comptes (RG1), conversion IAS 21 (RG2, RG3) avec écart de
conversion décomposé, rapprochements intragroupe (RG4).
Partie B, factures émises : mentions obligatoires de la réforme (RG5), doublons (RG6), classement de chaque
facture dans son flux réglementaire (RG7), données de paiement (RG8), canal (RG9).

Lancer : python -m groupe.controles   (écrit sorties/ et affiche le résumé ; code retour 1 si un contrôle bloquant échoue)
"""
import csv
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from groupe.referentiel import (CORRESPONDANCE_UK, DATE_ACQUISITION, DATE_CLOTURE, PLAN_GROUPE, PLAN_UK, SOCIETES,
                                TOLERANCE_EUR, cle_tva_fr, siren_valide)
from groupe.taux import taux_du_jour, taux_moyen

RACINE = Path(__file__).parents[1]
DONNEES, SORTIES = RACINE / "data", RACINE / "sorties"
COMPTE_ATTENTE = "471000"  # compte d'attente : un compte britannique sans correspondance y va, jamais en silence
OPTION_DEBITS = {"B"}       # sociétés ayant opté pour le paiement de la TVA d'après les débits
MOIS = ((date(2026, 10, 1), date(2026, 10, 31)), (date(2026, 11, 1), date(2026, 11, 30)))


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def balance_uk(jour: date) -> dict:
    return {r["nominal_code"]: round(float(r["debit_gbp"]) - float(r["credit_gbp"]), 2)
            for r in lire(DONNEES / "filiale_uk" / f"trial_balance_{jour.isoformat()}.csv")}


# --- Contrats de données (docs/07_DONNEES_FINANCIERES.md) ------------------------------------------------------

CONTRATS = {  # fichier (motif) : colonnes attendues, dans l'ordre
    "filiale_uk/trial_balance_*.csv": ["nominal_code", "name", "debit_gbp", "credit_gbp"],
    "intragroupe/U_factures_vers_A_*.csv": ["invoice_ref", "invoice_date", "amount_gbp"],
    "intragroupe/A_FEC_extrait_*.csv": ["JournalCode", "JournalLib", "EcritureNum", "EcritureDate", "CompteNum",
                                        "CompteLib", "CompAuxNum", "CompAuxLib", "PieceRef", "PieceDate",
                                        "EcritureLib", "Debit", "Credit", "EcritureLet", "DateLet", "ValidDate",
                                        "Montantdevise", "Idevise"],
    "intragroupe/M_frais_siege_vers_U_*.csv": ["piece", "date", "montant_eur", "comptabilise_par_U_gbp"],
    "factures/factures_emises_*.csv": None,  # colonnes = groupe.generer.COLONNES_FACTURES
    "bce/eur_gbp_quotidien.csv": ["date", "gbp_pour_1_eur"],
    "factures/factures_recues_etranger_*.csv": ["numero", "societe", "fournisseur", "fournisseur_pays", "date",
                                                "montant", "devise", "intragroupe"],
}


def verifier_contrats():
    """Refuse un fichier dont les colonnes ne sont pas celles du contrat, ou un mois incomplet (fichier absent)."""
    from groupe.generer import COLONNES_FACTURES
    erreurs = []
    for motif, colonnes in CONTRATS.items():
        fichiers = sorted(DONNEES.glob(motif))
        if not fichiers:
            erreurs.append(f"{motif} : aucun fichier")
        for f in fichiers:
            with open(f, encoding="utf-8") as h:
                entete = h.readline().strip().split(",")
            if entete != (colonnes or COLONNES_FACTURES):
                erreurs.append(f"{f.name} : colonnes {entete}")
    return erreurs


# --- A. Filiale britannique ------------------------------------------------------------------------------------

def convertir():
    """RG3 (IAS 21) : bilan au taux de clôture, capitaux propres au taux historique (date d'acquisition), résultat
    au taux moyen de chaque mois. Le solde qui reste est l'écart de conversion, que l'on recalcule ensuite par
    sa décomposition : il doit tomber au centime (contrôle C2)."""
    c, h = taux_du_jour(DATE_CLOTURE), taux_du_jour(DATE_ACQUISITION)
    moyens = [taux_moyen(d, f) for d, f in MOIS]
    tb = [balance_uk(DATE_ACQUISITION), balance_uk(date(2026, 10, 31)), balance_uk(DATE_CLOTURE)]
    lignes, resultats = [], [0.0, 0.0]
    for code, gbp in tb[2].items():
        nature = PLAN_UK[code][1]
        if nature == "PL":
            mvts = [tb[1].get(code, 0), gbp - tb[1].get(code, 0)]  # pas de résultat avant le rachat
            eur = sum(m / t for m, t in zip(mvts, moyens))
            for i, m in enumerate(mvts):
                resultats[i] -= m
            taux = "moyen mensuel"
        else:
            eur, taux = gbp / (c if nature == "BS" else h), "clôture" if nature == "BS" else "historique"
        compte, partenaire = CORRESPONDANCE_UK.get(code, (COMPTE_ATTENTE, None))
        lignes.append({"nominal": code, "libelle_uk": PLAN_UK[code][0], "compte_groupe": compte,
                       "partenaire": partenaire or "", "taux": taux, "solde_gbp": gbp, "solde_eur": round(eur, 2)})
    capitaux = -sum(v for k, v in tb[0].items() if PLAN_UK[k][1] == "EQ")
    ecart_solde = round(-sum(x["solde_eur"] for x in lignes), 2)  # à porter au 107000 (solde débit - crédit)
    decomposition = {
        "capitaux propres à l'acquisition": capitaux * (1 / c - 1 / h),
        "résultat d'octobre": resultats[0] * (1 / c - 1 / moyens[0]),
        "résultat de novembre": resultats[1] * (1 / c - 1 / moyens[1]),
    }
    explique = round(sum(decomposition.values()), 2)  # crédit positif = gain de conversion
    lignes.append({"nominal": "", "libelle_uk": "Écart de conversion", "compte_groupe": "107000", "partenaire": "",
                   "taux": "", "solde_gbp": 0.0, "solde_eur": ecart_solde})
    return lignes, {"taux_cloture": c, "taux_historique": h, "taux_moyens": moyens,
                    "ecart_conversion_credit": -ecart_solde, "ecart_explique": explique,
                    "decomposition": {k: round(v, 2) for k, v in decomposition.items()},
                    "resultat_gbp": [round(r, 2) for r in resultats]}


def controles_uk(lignes, conv):
    r = []
    sans = [x for x in lignes if x["compte_groupe"] == COMPTE_ATTENTE]
    r.append(("C1", "Correspondance des comptes britanniques", not sans,
              f"{len(sans)} compte(s) sans correspondance : " + ", ".join(
                  f"{x['nominal']} {x['libelle_uk']} ({x['solde_gbp']:,.2f} GBP en compte d'attente)" for x in sans)
              if sans else "tous les comptes ont une correspondance", [x["nominal"] for x in sans]))
    for jour in (DATE_ACQUISITION, date(2026, 10, 31), DATE_CLOTURE):
        s = round(sum(balance_uk(jour).values()), 2)
        if s:
            r.append(("C2", f"Balance britannique équilibrée au {jour}", False, f"déséquilibre {s} GBP", []))
    ecart = round(conv["ecart_conversion_credit"] - conv["ecart_explique"], 2)
    r.append(("C2", "Écart de conversion expliqué (tolérance : arrondis de ligne, 0,05 EUR)", abs(ecart) <= 0.05,
              f"{conv['ecart_conversion_credit']:,.2f} EUR, expliqué {conv['ecart_explique']:,.2f} EUR (reste {ecart})", []))
    return r


def rapprochements(conv):
    """RG4 : chaque flux avec la filiale britannique, vu des deux côtés, en euros au taux de clôture. L'écart est
    décomposé en causes connues ; ce qui reste inexpliqué au-delà de la tolérance fait échouer le contrôle."""
    c = conv["taux_cloture"]
    tb = balance_uk(DATE_CLOTURE)
    res, anomalies = [], []
    factures = lire(DONNEES / "intragroupe" / "U_factures_vers_A_2026-11.csv")
    fec = [x for x in lire(DONNEES / "intragroupe" / "A_FEC_extrait_401000_GRPU_2026-11.csv")
           if x["CompteNum"] == "401000"]
    vues = {x["PieceRef"] for x in fec}
    manquantes = [f for f in factures if f["invoice_ref"] not in vues]
    sans_devise = [x for x in fec if not x["Idevise"]]
    anomalies += [(f["invoice_ref"], "C3") for f in manquantes] + [(x["PieceRef"], "C4") for x in sans_devise]
    cote_u = tb["1103"] / c
    cote_a = sum(float(x["Credit"].replace(",", ".")) for x in fec)
    coupure = sum(float(f["amount_gbp"]) for f in manquantes) / c
    # A a comptabilisé chaque facture au taux du jour sans la réévaluer à la clôture : écart de change attendu.
    change = sum(float(f["amount_gbp"]) / c - float(f["amount_gbp"]) / taux_du_jour(date.fromisoformat(f["invoice_date"]))
                 for f in factures if f["invoice_ref"] in vues)
    res.append(("Créance de U sur A / dette de A", cote_u, cote_a,
                {"facture(s) non comptabilisée(s) par A (coupure)": coupure,
                 "dette en GBP de A non réévaluée au taux de clôture": change}))
    frais = lire(DONNEES / "intragroupe" / "M_frais_siege_vers_U_2026-11.csv")
    cote_m = sum(float(x["montant_eur"]) for x in frais)
    cote_u2 = -tb["2105"] / c
    non_reevalue = cote_u2 - sum(float(x["montant_eur"]) * c for x in frais) / c
    if abs(non_reevalue) > TOLERANCE_EUR:
        anomalies += [(x["piece"], "C5") for x in frais]
    res.append(("Dette de U envers M / créance de M", cote_u2, cote_m,
                {"dette en EUR de U non réévaluée au taux de clôture (taux budget 0,85)": non_reevalue}))
    sortie = []
    for libelle, a, b, causes in res:
        reste = round(a - b - sum(causes.values()), 2)
        sortie.append({"flux": libelle, "cote_1_eur": round(a, 2), "cote_2_eur": round(b, 2), "ecart": round(a - b, 2),
                       "causes": {k: round(v, 2) for k, v in causes.items()}, "inexplique": reste,
                       "ok": abs(reste) <= TOLERANCE_EUR})
    return sortie, anomalies, sans_devise


# --- B. Factures émises ---------------------------------------------------------------------------------------

def flux(f):
    """RG7 : dans quel circuit réglementaire passe la facture."""
    if f["client_type"] == "particulier":
        return "e-reporting B2C (agrégé par jour)"
    if f["client_pays"] != "FR":
        return "e-reporting B2B international (facture par facture)"
    if f["client_type"] == "public":
        return "facture électronique (entité publique)"
    return "facture électronique B2B (plateforme agréée)"


def controles_factures(factures):
    anomalies, detail = [], []
    vues = defaultdict(list)
    for f in factures:
        fl = flux(f)
        codes = []
        if fl.startswith("facture électronique"):
            if not f["client_siren"]:
                codes.append("F1")
            elif not siren_valide(f["client_siren"]):
                codes.append("F2")
            elif f["client_type"] == "entreprise" and f["client_tva"] != cle_tva_fr(f["client_siren"]):
                codes.append("F3")
            if not f["categorie_operation"]:
                codes.append("F4")
            if f["societe"] in OPTION_DEBITS and f["option_debits_mentionnee"] != "1":
                codes.append("F5")
            if f["livraison_adresse_differente"] == "1" and f["mention_adresse_livraison"] != "1":
                codes.append("F6")
        cle = (f["societe"], f["client_id"], f["date"], f["montant_ht"])
        if vues[cle]:
            codes.append("F7")
        vues[cle].append(f["numero"])
        # RG8 : données de paiement seulement si la TVA est exigible à l'encaissement (prestations, sans option
        # pour les débits) et si le client n'autoliquide pas (client étranger assujetti).
        paiement = ("PS" in f["categorie_operation"] or not f["categorie_operation"]) and f["societe"] not in OPTION_DEBITS \
            and f["client_pays"] == "FR" and f["client_type"] != "particulier"
        hors_circuit = fl.startswith("facture électronique") and f["canal"] not in ("edi", "portail_public")
        anomalies += [(f["numero"], c) for c in codes]
        detail.append({**f, "flux": fl, "anomalies": " ".join(codes),
                       "donnees_paiement": "statut Encaissée" if paiement else "",
                       "canal_non_conforme": int(hors_circuit)})
    return detail, anomalies


def e_reporting(detail):
    """Données à transmettre hors facture électronique : B2B international facture par facture, B2C agrégé par jour,
    et acquisitions de services auprès de la filiale britannique (factures reçues)."""
    lignes = []
    for f in detail:
        if f["flux"].startswith("e-reporting B2B"):
            lignes.append([f["societe"], SOCIETES[f["societe"]][1], "vente", f["numero"], f["date"], f["client_pays"],
                           f["categorie_operation"], f["montant_ht"], f["tva"], "1" if f["intragroupe"] else "0"])
    jour = defaultdict(lambda: [0.0, 0.0])
    for f in detail:
        if f["flux"].startswith("e-reporting B2C"):
            jour[(f["societe"], f["date"])][0] += float(f["montant_ht"])
            jour[(f["societe"], f["date"])][1] += float(f["tva"])
    for (soc, d), (ht, tva) in sorted(jour.items()):
        lignes.append([soc, SOCIETES[soc][1], "vente B2C (total du jour)", "", d, "FR", "LB", f"{ht:.2f}", f"{tva:.2f}", "0"])
    for r in lire(DONNEES / "factures" / "factures_recues_etranger_2026-11.csv"):
        eur = float(r["montant"]) / taux_du_jour(date.fromisoformat(r["date"]))
        lignes.append([r["societe"], SOCIETES[r["societe"]][1], "acquisition de services", r["numero"], r["date"],
                       r["fournisseur_pays"], "PS", f"{eur:.2f}", "0.00", "1"])
    return lignes


# --- Orchestration --------------------------------------------------------------------------------------------

def executer():
    erreurs = verifier_contrats()
    if erreurs:
        raise ValueError("contrat de données non respecté : " + " ; ".join(erreurs))
    lignes, conv = convertir()
    ctrl = controles_uk(lignes, conv)
    rappro, anomalies_ig, _ = rapprochements(conv)
    factures = lire(DONNEES / "factures" / "factures_emises_2026-11.csv")
    detail, anomalies_f = controles_factures(factures)
    trouvees = {("7505", "C1")} if any(c[0] == "C1" and not c[2] for c in ctrl) else set()
    trouvees |= set(anomalies_ig) | set(anomalies_f)
    attendues = {(r["piece"], r["code"]) for r in lire(DONNEES / "catalogue_anomalies.csv")}
    return {"conversion": conv, "liasse": lignes, "controles_uk": ctrl, "rapprochements": rappro,
            "factures": detail, "e_reporting": e_reporting(detail), "trouvees": trouvees, "attendues": attendues}


def ecrire_sorties(r):
    SORTIES.mkdir(exist_ok=True)

    def csv_(nom, colonnes, lignes):
        with open(SORTIES / nom, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(colonnes)
            w.writerows(lignes)

    csv_("liasse_filiale_uk_2026-11.csv", list(r["liasse"][0]), [list(x.values()) for x in r["liasse"]])
    csv_("factures_controlees_2026-11.csv", list(r["factures"][0]), [list(x.values()) for x in r["factures"]])
    csv_("e_reporting_2026-11.csv", ["societe", "siren", "operation", "numero", "date", "pays", "categorie",
                                     "montant_ht_eur", "tva_eur", "intragroupe"], r["e_reporting"])
    json.dump({"conversion": r["conversion"], "rapprochements": r["rapprochements"],
               "controles_uk": [{"code": c[0], "libelle": c[1], "ok": c[2], "detail": c[3]} for c in r["controles_uk"]]},
              open(SORTIES / "resume_2026-11.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    r = executer()
    ecrire_sorties(r)
    conv = r["conversion"]
    print(f"Taux BCE : clôture {conv['taux_cloture']}, historique {conv['taux_historique']}, "
          f"moyens {', '.join(f'{t:.5f}' for t in conv['taux_moyens'])}")
    for code, lib, ok, det, _ in r["controles_uk"]:
        print(f"{'OK ' if ok else 'KO '} {code} {lib} : {det}")
    for x in r["rapprochements"]:
        print(f"{'OK ' if x['ok'] else 'KO '} {x['flux']} : écart {x['ecart']:,.2f} EUR, causes {x['causes']}, "
              f"inexpliqué {x['inexplique']}")
    d = r["factures"]
    print("Flux :", dict(Counter(f["flux"] for f in d)))
    b2b = [f for f in d if f["flux"].startswith("facture électronique")]
    print(f"Canal non conforme : {sum(f['canal_non_conforme'] for f in b2b)} sur {len(b2b)} factures électroniques attendues")
    print("Anomalies par code :", dict(sorted(Counter(c for _, c in r["trouvees"]).items())))
    manquees, en_trop = r["attendues"] - r["trouvees"], r["trouvees"] - r["attendues"]
    print(f"Recette : {len(r['attendues'] & r['trouvees'])}/{len(r['attendues'])} anomalies injectées trouvées, "
          f"{len(en_trop)} signalement(s) hors catalogue {sorted(en_trop) if en_trop else ''}"
          f"{' manquées : ' + str(sorted(manquees)) if manquees else ''}")
    bloquant = not all(c[2] for c in r["controles_uk"] if c[0] == "C2") or not all(x["ok"] for x in r["rapprochements"])
    return 1 if bloquant else 0


if __name__ == "__main__":
    raise SystemExit(main())
