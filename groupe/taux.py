"""Taux de référence BCE (réels) : livres pour 1 euro. Source : data/bce/eur_gbp_quotidien.csv (API data-api.ecb.europa.eu).
RG2 : un jour sans cotation (week-end, jour férié TARGET) prend le dernier taux publié avant lui.
"""
import csv
from datetime import date
from functools import lru_cache
from pathlib import Path

FICHIER = Path(__file__).parents[1] / "data" / "bce" / "eur_gbp_quotidien.csv"


@lru_cache(maxsize=1)
def serie():
    with open(FICHIER, encoding="utf-8") as f:
        return sorted((date.fromisoformat(r["date"]), float(r["gbp_pour_1_eur"])) for r in csv.DictReader(f))


def taux_du_jour(d: date) -> float:
    avant = [t for j, t in serie() if j <= d]
    if not avant:
        raise ValueError(f"aucun taux BCE publié au {d}")
    return avant[-1]


def taux_moyen(debut: date, fin: date) -> float:
    """Moyenne arithmétique des cotations publiées dans la période (RG2)."""
    t = [x for j, x in serie() if debut <= j <= fin]
    return sum(t) / len(t)
