# 02. État des lieux et journal des décisions

L'état des lieux part des données de novembre 2026 : trois balances britanniques, l'extrait du FEC de
Démo Logistique, les 273 factures émises par les sociétés françaises. Les chiffres viennent de
`python -m groupe.controles`. Ce document ne s'appuie sur aucun entretien : chaque constat se relit
dans les données.

## Écarts de pratiques entre la France et le Royaume-Uni

| Sujet | Sociétés françaises | Filiale britannique | Conséquence pour le groupe |
|---|---|---|---|
| Plan de comptes | PCG, comptes à 6 chiffres | codes « nominal » à 4 chiffres, regroupés autrement (ex. *2210 PAYE and National Insurance* mélange impôt prélevé et charges sociales) | une table de correspondance est nécessaire, avec un propriétaire |
| Devise | EUR | GBP | conversion IAS 21 chaque mois |
| Dettes et créances en devise | réévaluées au taux de clôture | dette de 5 000 EUR envers la mère gardée au **taux budget 0,85** | 90,43 EUR d'écart intragroupe en novembre |
| Créances et dettes intragroupe | compte 411/401 + code auxiliaire `GRPx` | comptes dédiés 1103 / 2105 | la correspondance indique la société partenaire |
| Création de comptes | plan figé, créé par le groupe | créés librement par l'équipe locale | compte 7505 (1 240 GBP) apparu en novembre, sans correspondance |
| Coupure intragroupe | factures saisies à réception | factures émises le dernier jour du mois | facture INV-U-1106 (10 612,16 GBP) absente chez Démo Logistique |
| Saisie des factures en devise | colonnes `Montantdevise` / `Idevise` du FEC | sans objet | 1 facture sur 5 saisie sans devise : impossible à réévaluer automatiquement |
| Facturation | PDF par mail (171), EDI (46), papier (27), portail public (4) | logiciel britannique, PDF | 198 factures sur 248 émises hors circuit en novembre (80 %) |

## Données de facture des sociétés françaises (novembre 2026)

| Contrôle | Résultat |
|---|---|
| SIREN du client absent (F1) | 4 factures |
| SIREN invalide, clé de Luhn (F2) | 2 |
| Numéro de TVA du client incohérent avec son SIREN (F3) | 1 |
| Catégorie de l'opération absente (F4) | 3 |
| Option pour les débits non mentionnée par Démo Services (F5) | 5 : l'ancien modèle de facture est encore utilisé |
| Adresse de livraison différente non mentionnée (F6) | 3 |
| Même facture envoyée par deux canaux (F7) | 1 |

Sur 273 factures, 18 ont une mention obligatoire manquante ou fausse. Une plateforme agréée rejetterait
une partie de ces factures, et le client ne pourrait pas les recevoir.

## Journal des décisions

| # | Date | Décision | Alternatives écartées | Raison | Validé par |
|---|---|---|---|---|---|
| D1 | 02/12 | La filiale garde son plan et son logiciel. Le groupe passe par une **table de correspondance** maintenue par le contrôle de gestion. | imposer le PCG à la filiale | le logiciel britannique et les déclarations locales (VAT, PAYE) reposent sur le plan local : le changer coûte plus que la table | DAF |
| D2 | 02/12 | Les taux viennent de la **BCE** (taux de référence quotidien). Un jour sans cotation prend le dernier taux publié. | taux de la banque, taux budget | source publique, gratuite, opposable, identique pour tous | DAF |
| D3 | 03/12 | Conversion IAS 21 : bilan au taux de clôture, capitaux propres au taux historique du rachat, résultat au **taux moyen mensuel**. L'écart va au compte 107000. | taux moyen annuel, taux du jour de chaque écriture | précision suffisante (IAS 21 § 40 admet un taux moyen si le cours ne varie pas fortement) ; calcul refaisable par n'importe qui | DAF, commissaire aux comptes informé |
| D4 | 03/12 | Comptes groupe créés pour la filiale : 107000, 261300, 442100, 606100, 611000, 706430. | ranger dans les comptes existants | ne pas mélanger sous-traitance et achats de marchandises, ni impôt prélevé et charges sociales | contrôle de gestion |
| D5 | 04/12 | Un compte britannique sans correspondance va au **compte d'attente 471000**. Le contrôle C1 bloque la liasse jusqu'à la décision. | rejeter toute la balance | la liasse reste produite ; on ne perd pas un jour pour un compte de 1 240 GBP | référent projet |
| D6 | 04/12 | La filiale réévalue ses soldes en euros au taux de clôture **avant** d'envoyer sa balance. | réévaluer côté groupe | la correction doit être faite dans les livres locaux, sinon l'écart revient chaque mois | DAF, comptable UK |
| D7 | 07/12 | Écart intragroupe toléré : **1 EUR**. Au-delà, il doit être expliqué par une cause connue (coupure, change). | 0 EUR, ou un pourcentage | les arrondis de conversion existent ; un pourcentage cacherait des écarts sur les gros flux | DAF |
| D8 | 07/12 | Les factures entre sociétés françaises du groupe passent par la plateforme agréée, comme les autres. | facturation interne hors circuit | ce sont des sociétés assujetties distinctes (le groupe n'a pas constitué d'assujetti unique à la TVA) | DAF, fiscaliste |
| D9 | 08/12 | Les contrôles F1 à F7 tournent **avant** le dépôt sur la plateforme, pas après un rejet. | laisser la plateforme rejeter | un rejet coûte un aller-retour et retarde l'encaissement | référent projet, DSI |
| D10 | 08/12 | Le déploiement de l'émission se fait par vagues, dans l'ordre B, A puis M. | tout basculer d'un coup | B a un seul canal (PDF) ; M cumule EDI, portail public, caisse et export | DAF |

### Critères pour l'appel d'offres de la plateforme agréée (hors périmètre, à transmettre aux achats)

- Immatriculation sur la liste publiée par l'administration.
- Formats du socle (Factur-X, UBL, CII) en émission comme en réception.
- E-reporting B2B international et B2C, données de paiement, au rythme du régime réel normal mensuel (trois transmissions par mois).
- API pour l'ERP et restitution des statuts du cycle de vie.
- Gestion multi-SIREN : un seul contrat pour les trois sociétés.
