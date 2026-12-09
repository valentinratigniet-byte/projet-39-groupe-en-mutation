# 05. Des besoins métiers aux règles de gestion

Ce document relie trois équipes : finance, opérationnels et informatique. Chaque besoin y devient une
règle de gestion (RG), chaque règle devient un contrôle, et chaque contrôle a son test. Avec cette
chaîne, on peut répondre à deux questions : « pourquoi ce contrôle existe-t-il ? » et « ce besoin est-il
couvert ? ».

> **Comment les besoins ont été établis.** Le groupe est fictif, aucun entretien n'a donc eu lieu et
> aucun n'est inventé. Chaque besoin s'appuie sur une **preuve** : un constat chiffré de l'état des lieux
> ([02](02_ETAT_DES_LIEUX_ET_DECISIONS.md)) ou une obligation des textes. Pour un vrai projet, la colonne
> « Porté par » donne la personne à interroger pour confirmer ou corriger le besoin.

## Besoins, par équipe

| # | Porté par | Besoin, dans les mots du métier | Preuve | Priorité (MoSCoW) |
|---|---|---|---|---|
| B1 | DAF | « Je veux la filiale dans le reporting du groupe à J+3, en euros, au plan groupe. » | aucune remontée en EUR aujourd'hui | Must |
| B2 | Contrôle de gestion | « Je dois pouvoir expliquer l'écart de conversion au comité, ligne par ligne. » | 26 219,87 EUR d'écart en novembre | Must |
| B3 | Contrôle de gestion | « Un compte britannique inconnu ne doit pas passer en silence. » | 7505 apparu en novembre | Must |
| B4 | Comptables FR et UK | « Quand l'intragroupe ne colle pas, je veux savoir pourquoi sans tout repointer. » | 12 706,51 EUR d'écart sur un flux | Must |
| B5 | Comptable UK | « Je garde mon logiciel et mes déclarations britanniques. » | D1 : changer de plan coûte plus que la table | Must |
| B6 | Fiscal / DAF | « Nos factures doivent porter les nouvelles mentions obligatoires. » | CGI ann. II art. 242 nonies A ; 18 factures sur 273 incomplètes | Must |
| B7 | ADV (opérationnels) | « Je veux savoir qu'une facture est fausse avant que le client la reçoive, pas après un rejet. » | un rejet repousse l'encaissement | Must |
| B8 | ADV / clients | « Un client ne doit jamais recevoir deux fois la même facture. » | 1 doublon par deux canaux en novembre | Must |
| B9 | Fiscal | « Les ventes à l'étranger, au comptoir et les achats à la filiale doivent être déclarés, sans ressaisie. » | e-reporting obligatoire depuis le 01/09/2026 (ETI) | Must |
| B10 | Trésorerie / fiscal | « On ne transmet les encaissements que quand la loi le demande. » | données de paiement seulement si la TVA est exigible à l'encaissement | Should |
| B11 | Acheteurs (opérationnels) | « Je veux contester une facture sans la perdre dans les mails. » | validation par mail aujourd'hui | Should |
| B12 | DAF | « Je veux suivre la bascule société par société. » | 198 factures sur 248 hors circuit | Should |
| B13 | DSI | « Une règle de gestion doit être écrite une seule fois, testée, et rejouable. » | contrôles aujourd'hui dans des tableurs | Must |
| B14 | DSI / équipe data | « Je dois savoir qui est propriétaire de chaque donnée et quel format attendre. » | trial balance et extrait FEC sans format convenu | Must |
| B15 | DSI | « Le choix de la plateforme agréée doit reposer sur des critères écrits. » | appel d'offres à venir | Could (hors périmètre, critères fournis) |
| B16 | Comptable UK | « Je veux une procédure en anglais. » | équipe britannique | Should |

## Traçabilité besoin → règle de gestion → contrôle → test → livrable

| Besoin | Règle de gestion | Contrôle | Test de recette (`tests/test_recette.py`) | Livrable |
|---|---|---|---|---|
| B1 | RG1 correspondance, RG3 conversion | C1, C2 | `test_ecart_de_conversion_explique` | liasse en EUR (`sorties/`) |
| B2 | RG2 taux BCE, RG3 décomposition de l'écart | C2 | `test_ecart_de_conversion_explique`, `test_taux_bce_jour_sans_cotation` | `resume_2026-11.json` |
| B3 | RG1, compte d'attente | C1 | `test_anomalies_injectees_toutes_trouvees_sans_faux_positif` | rapport des contrôles |
| B4 | RG4 rapprochement avec causes | C3, C4, C5 | `test_rapprochements_intragroupe_expliques` | rapport des contrôles |
| B5 | D1 (table de correspondance) | C1 | idem B3 | [06 Spécifications](06_SPECIFICATIONS.md) RG1 |
| B6 | RG5 mentions obligatoires | F1 à F6 | `test_siren_et_tva`, recette 23/23 | `factures_controlees_2026-11.csv` |
| B7 | RG5, contrôle avant dépôt (D9) | F1 à F7 | recette 23/23 | processus P1 |
| B8 | RG6 doublons | F7 | recette 23/23 | processus P1 |
| B9 | RG7 classement du flux | - | `test_classement_des_flux` | `e_reporting_2026-11.csv` |
| B10 | RG8 données de paiement | - | `test_donnees_paiement_seulement_tva_a_l_encaissement` | colonne `donnees_paiement` |
| B11 | statuts du cycle de vie | - | - (relève de la plateforme) | processus P2 |
| B12 | RG9 canal | - | - (indicateur) | [08 Déploiement](08_DEPLOIEMENT.md), indicateurs |
| B13 | toutes | toutes | CI à chaque push | `groupe/`, `.github/workflows/ci.yml` |
| B14 | contrats de données | contrôles de format | régénération identique en CI | [07 Données financières](07_DONNEES_FINANCIERES.md) |
| B15 | - | - | - | critères dans [02](02_ETAT_DES_LIEUX_ET_DECISIONS.md) |
| B16 | D6 | C5 | - | [09 UK playbook](09_UK_PLAYBOOK_EN.md) |

Tous les besoins « Must » ont une règle de gestion et un test automatique. Les besoins sans test automatique
(B11, B12, B15) relèvent d'un outil tiers ou d'un indicateur de pilotage.
