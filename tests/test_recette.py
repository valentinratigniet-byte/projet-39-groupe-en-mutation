"""Recette : chaque anomalie injectée est trouvée, rien d'autre n'est signalé, les montants tombent juste."""
from datetime import date

from groupe.controles import executer, flux
from groupe.referentiel import cle_tva_fr, siren_valide
from groupe.taux import taux_du_jour

R = executer()


def test_anomalies_injectees_toutes_trouvees_sans_faux_positif():
    assert R["trouvees"] == R["attendues"]
    assert len(R["attendues"]) == 23


def test_ecart_de_conversion_explique():
    conv = R["conversion"]
    assert abs(conv["ecart_conversion_credit"] - conv["ecart_explique"]) <= 0.05
    assert abs(sum(x["solde_eur"] for x in R["liasse"])) < 0.005  # la liasse en EUR est équilibrée


def test_rapprochements_intragroupe_expliques():
    assert all(x["ok"] for x in R["rapprochements"])


def test_taux_bce_jour_sans_cotation():
    assert taux_du_jour(date(2026, 11, 29)) == taux_du_jour(date(2026, 11, 27))  # dimanche -> vendredi


def test_siren_et_tva():
    assert siren_valide("000000018") and not siren_valide("000000019") and not siren_valide("12345678")
    assert cle_tva_fr("000000018") == "FR66000000018"


def test_classement_des_flux():
    base = {"client_type": "entreprise", "client_pays": "FR"}
    assert flux(base).startswith("facture électronique B2B")
    assert flux({**base, "client_pays": "GB"}).startswith("e-reporting B2B international")
    assert flux({**base, "client_type": "particulier"}).startswith("e-reporting B2C")
    assert flux({**base, "client_type": "public"}).startswith("facture électronique (entité publique)")


def test_donnees_paiement_seulement_tva_a_l_encaissement():
    d = R["factures"]
    assert not any(f["donnees_paiement"] for f in d if f["societe"] == "B")      # option pour les débits
    assert not any(f["donnees_paiement"] for f in d if f["client_pays"] != "FR")  # autoliquidation
    assert all(f["donnees_paiement"] for f in d if f["societe"] == "A" and f["client_pays"] == "FR"
               and f["client_type"] == "entreprise")


def test_contrat_de_donnees(tmp_path, monkeypatch):
    import shutil
    import groupe.controles as c
    assert c.verifier_contrats() == []
    shutil.copytree(c.DONNEES, tmp_path / "data")
    tb = tmp_path / "data" / "filiale_uk" / "trial_balance_2026-11-30.csv"
    tb.write_text(tb.read_text(encoding="utf-8").replace("debit_gbp", "debit"), encoding="utf-8")
    monkeypatch.setattr(c, "DONNEES", tmp_path / "data")
    assert any("trial_balance_2026-11-30" in e for e in c.verifier_contrats())
