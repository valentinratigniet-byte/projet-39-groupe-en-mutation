# 03. Matrice d'impacts

Chaque ligne indique un changement, ce qu'il touche et la réponse prévue. Les références RG et C/F renvoient aux
[spécifications](04_SPECIFICATIONS.md). Échelle d'impact : 1 faible, 2 moyen, 3 fort.

| # | Changement | Comptabilité | Données | Systèmes | Processus | Organisation | Impact | Réponse |
|---|---|---|---|---|---|---|---|---|
| I1 | Filiale tenue en GBP | écart de conversion en capitaux propres (107000), résultat converti au taux moyen | taux BCE quotidiens à charger et historiser | référentiel de taux | reporting mensuel de la filiale | le contrôle de gestion explique l'écart chaque mois | 3 | RG2, RG3, C2 |
| I2 | Plan de comptes britannique | 6 comptes groupe créés (D4) | table de correspondance, propriétaire nommé | aucune modification du logiciel UK (D1) | mise à jour de la table quand un compte apparaît | l'équipe UK prévient avant de créer un compte | 3 | RG1, C1 |
| I3 | Nouveaux flux intragroupe U ↔ A, U ↔ M | éliminations en consolidation, réévaluation des soldes en devise | codes partenaires dans la correspondance | extrait FEC avec devise | rapprochement mensuel des deux côtés | arbitrage d'écart entre deux équipes, en anglais | 3 | RG4, C3, C4, C5 |
| I4 | Réception obligatoire par plateforme agréée | rien ne change dans les écritures, mais la pièce change de forme | statuts du cycle de vie à stocker avec la facture | connecteur plateforme → ERP | rejet, refus, litige deviennent des statuts tracés | les acheteurs valident dans l'outil, plus par mail | 2 | processus [reception_facture](../bpmn/reception_facture.png) |
| I5 | Émission obligatoire (ETI) | aucune écriture nouvelle | 4 nouvelles mentions : SIREN du client, catégorie, option débits, adresse de livraison | modèle de facture, fichier clients | fin du PDF par mail et du papier pour le B2B domestique | les ADV changent d'outil, par vagues | 3 | RG5, RG6, RG9, F1 à F7 |
| I6 | E-reporting B2B international et B2C | sans effet sur les écritures | 31 lignes en novembre (4 ventes internationales, 6 acquisitions auprès de U, 21 totaux B2C journaliers) | extraction vers la plateforme, 3 fois par mois | rapprochement e-reporting / comptabilité avant chaque envoi | un responsable par société | 2 | RG7, sortie `e_reporting_2026-11.csv` |
| I7 | Données de paiement | aucun effet sur le calcul de la TVA, qui reste exigible à l'encaissement | statut « Encaissée » pour 81 factures (77 de Démo Logistique ; 4 de Démo Distribution : 2 refacturations de frais de siège et 2 factures sans catégorie, comptées par prudence) | lettrage bancaire → statut | l'encaissement déclenche le statut | la trésorerie alimente la fiscalité | 2 | RG8 |
| I8 | Coupure intragroupe en fin de mois | facture non parvenue à provisionner | date d'émission comparée à la date de saisie | aucun | contrôle avant clôture | règle de coupure commune FR / UK | 2 | C3, provision |
| I9 | Pratiques différentes FR / UK | réévaluation au taux de clôture imposée (D6) | aucun | aucun | procédure de clôture UK réécrite | formation en anglais de l'équipe UK | 2 | [playbook EN](06_UK_PLAYBOOK_EN.md) |

## Ce que le croisement des deux sujets apporte

Les 6 factures de Démo Freight Ltd à Démo Logistique remontent en **e-reporting d'acquisition**
(factures reçues). Démo Logistique n'en a comptabilisé que 5. Le flux déclaratif contient donc une
facture que la comptabilité n'a pas : la même anomalie de coupure apparaît des deux côtés. Sans
rapprochement, le groupe déclarerait à l'administration une opération absente de ses comptes du mois.
Les contrôles C3 et l'extraction d'e-reporting lisent les mêmes factures, si bien que l'écart ressort
une seule fois, à un seul endroit.
