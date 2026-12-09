# Projet 39 : un groupe en mutation, rachat d'une filiale britannique et facture électronique

![CI](https://github.com/valentinratigniet-byte/projet-39-groupe-en-mutation/actions/workflows/ci.yml/badge.svg)

**Le rôle tenu : référent d'un projet finance, du cadrage jusqu'au déploiement.** Un petit groupe
français rachète un transporteur britannique le 1er octobre 2026. Au même moment, la réforme de la
facture électronique entre en vigueur. Le projet évalue l'impact des deux changements sur la
comptabilité, les données et les systèmes. Il dessine les processus cibles et repère ce qui s'automatise.
Il écrit les spécifications, puis les code et les recette sur les données de novembre. Il prépare le
déploiement, en français et en anglais.

> Le groupe est fictif, et déclaré comme tel : c'est celui du
> [projet 32](https://github.com/valentinratigniet-byte/projet-32-cloture-mensuelle), auquel s'ajoute une
> filiale. Deux éléments sont réels : les **taux de change** (BCE) et les **règles de la réforme**,
> relues dans les textes de la DGFiP de juillet et septembre 2026. Les sources sont citées dans la
> [note de cadrage](docs/01_NOTE_DE_CADRAGE.md).

## Ce que montre novembre 2026

| Constat | Chiffre | Où |
|---|---|---|
| Écart de conversion IAS 21 de la filiale, gain en capitaux propres | **26 219,87 EUR**, expliqué à 0,01 EUR près (arrondis) | RG3, contrôle C2 |
| Compte britannique sans correspondance dans le plan groupe | 1 (7505, 1 240 GBP), mis en compte d'attente | RG1, C1 |
| Écart intragroupe filiale ↔ Démo Logistique | 12 706,51 EUR : coupure (12 710,70) et change non réévalué (−4,19), **0 inexpliqué** | RG4, C3 |
| Dette en euros de la filiale gardée au taux budget | 90,43 EUR d'écart | C5 |
| Factures B2B domestiques encore émises par PDF ou papier | **198 sur 248 (80 %)** | RG9 |
| Factures aux mentions obligatoires manquantes ou fausses | 18 sur 273 | RG5, F1 à F6 |
| Lignes d'e-reporting produites sans ressaisie | 31 (4 ventes internationales, 6 acquisitions auprès de la filiale, 21 totaux B2C) | RG7 |
| Recette | **23 anomalies injectées sur 23 trouvées, 0 fausse alerte** | `tests/` |

Les deux sujets se croisent. Les factures de la filiale britannique à Démo Logistique ne sont pas des
factures électroniques, mais elles doivent être déclarées en e-reporting. La facture non comptabilisée en
novembre apparaît donc dans la déclaration et pas dans les comptes. Le même contrôle la trouve des deux
côtés.

## Les livrables, mission par mission

| Mission | Livrable |
|---|---|
| Travailler en transversal avec les équipes finance, opérationnelles et informatiques, et traduire les besoins métiers en **règles de gestion** | [05 Besoins et règles de gestion](docs/05_BESOINS_ET_REGLES_DE_GESTION.md) : 16 besoins par équipe, puis la chaîne besoin → règle → contrôle → test → livrable |
| **Cadrer** le projet | [01 Note de cadrage](docs/01_NOTE_DE_CADRAGE.md) : objectifs chiffrés, périmètre, RACI, planning, risques, et 5 propositions à la DAF au-delà de la demande |
| **Analyser les pratiques existantes** | [02 État des lieux et journal des décisions](docs/02_ETAT_DES_LIEUX_ET_DECISIONS.md) : écarts FR / UK chiffrés, 10 décisions avec les alternatives écartées |
| **Évaluer les impacts** sur la comptabilité, les données et les systèmes | [03 Matrice d'impacts](docs/03_MATRICE_IMPACTS.md) : comptabilité, données, systèmes, processus, organisation |
| **Concevoir les processus comptables**, repérer les étapes automatisables | [04 Processus et automatisation](docs/04_PROCESSUS_ET_AUTOMATISATION.md) : 3 BPMN ([émission](bpmn/emission_facture.png), [réception](bpmn/reception_facture.png), [reporting de la filiale](bpmn/reporting_filiale_uk.png)), grille de 16 étapes dont 10 automatisables |
| **Faire évoluer les outils** : spécifications fonctionnelles | [06 Spécifications](docs/06_SPECIFICATIONS.md) : règles RG1 à RG9 et évolutions des outils EV1 à EV6, avec critères d'acceptation |
| **Fiabiliser les données financières** avec les équipes data | [07 Données financières](docs/07_DONNEES_FINANCIERES.md) : rôles finance / data, contrats de données contrôlés, dictionnaire, indicateurs de qualité ; code `groupe/` et recette en CI |
| **Accompagner la mise en œuvre**, veiller à la cohérence des pratiques | [08 Déploiement](docs/08_DEPLOIEMENT.md) : vagues, gouvernance, règles de cohérence, glossaire FR / EN, formation, guide d'une page |
| **Anglais** opérationnel | [09 UK playbook and executive summary](docs/09_UK_PLAYBOOK_EN.md) |

![Reporting mensuel de la filiale britannique, processus cible](bpmn/reporting_filiale_uk.png)

## Comment c'est construit

```
data/bce/                 taux de référence BCE EUR/GBP, réels (API data-api.ecb.europa.eu)
data/filiale_uk/          trial balances en GBP au rachat, au 31/10 et au 30/11 (générées)
data/intragroupe/         factures de la filiale, extrait du FEC de Démo Logistique, frais de siège (générés)
data/factures/            273 factures émises en novembre avec les champs de la réforme (générées)
data/catalogue_anomalies.csv   les 23 anomalies injectées, pour que la recette prouve qu'on les trouve
groupe/referentiel.py     sociétés, plan groupe, plan britannique, table de correspondance, SIREN et TVA
groupe/taux.py            taux du jour et taux moyen (RG2)
groupe/controles.py       contrats de données, règles RG1 à RG9 ; écrit sorties/
bpmn/                     3 processus cibles (XML BPMN 2.0, rendus avec bpmn-js)
```

- Les données sont générées avec une graine fixe : en CI, la régénération doit redonner exactement les fichiers publiés.
- Les SIREN sont fictifs (`00000xxxC`), avec une clé de Luhn valide pour que les contrôles portent sur de vrais calculs.
- Les tâches automatiques des BPMN (icône d'engrenage) sont celles que `controles.py` réalise. Les tâches humaines
  restent des décisions : choisir un compte, arbitrer un écart, valider.

## Lancer

```bash
python -m groupe.generer      # régénère data/ (identique à la version publiée)
python -m groupe.controles    # contrôles du mois -> sorties/ ; code retour 1 si un contrôle bloquant échoue
python -m pytest -q tests     # recette
python bpmn/construire.py     # régénère les .bpmn
```

Python 3.12, bibliothèque standard seulement (pytest pour la recette).

## Limites

- Les factures et les balances sont simulées. Elles suivent les formats réels (FEC, trial balance), mais ce
  ne sont pas des données d'entreprise.
- Le classement « ETI » des sociétés est une hypothèse du scénario. La taille s'apprécie société par
  société.
- Ce n'est pas un connecteur de plateforme agréée. Les contrôles produisent ce qu'une plateforme
  attendrait (données de facture, statuts, e-reporting), sans l'envoyer.
- L'e-reporting suit les textes en vigueur en septembre 2026. Les fréquences et le contenu exact se
  vérifient dans les annexes de la DGFiP avant tout paramétrage.
