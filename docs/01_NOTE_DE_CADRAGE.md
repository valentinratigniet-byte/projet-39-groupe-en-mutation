# 01. Note de cadrage

> Groupe fictif, déclaré comme tel. Seuls les taux de change (BCE) et les règles de la réforme
> (textes DGFiP) sont réels. Les sources figurent en fin de note.

## Contexte

Le Groupe Démo est le groupe du [projet 32](https://github.com/valentinratigniet-byte/projet-32-cloture-mensuelle) : Démo
Distribution (mère, négoce), Démo Logistique (transport) et Démo Services. Il a automatisé sa clôture
mensuelle. Deux changements arrivent en même temps :

1. **Le rachat de Démo Freight Ltd, le 1er octobre 2026.** C'est un transporteur britannique qui tient
   ses comptes en livres, avec un plan de comptes britannique et un logiciel britannique. Il fait déjà
   du transport pour Démo Logistique (Douvres - Calais) et paie des frais de siège à la mère.
2. **La réforme de la facturation électronique.** Depuis le 1er septembre 2026, toutes les sociétés
   françaises doivent pouvoir recevoir des factures électroniques par une plateforme agréée. Les
   grandes entreprises et les ETI doivent aussi émettre leurs factures et transmettre l'e-reporting.
   **Hypothèse du scénario** : le groupe est une ETI, donc l'émission est obligatoire pour les trois
   sociétés françaises. La taille se vérifie société par société, selon la question 1.1 de la FAQ DGFiP.

Ces deux sujets se croisent. Les factures de transport de la filiale britannique à Démo Logistique ne
sont pas des factures électroniques au sens de la réforme : le fournisseur n'est pas établi en France.
Elles relèvent de l'**e-reporting** (acquisition de services auprès d'un prestataire étranger). Les
frais de siège facturés par la mère à la filiale relèvent aussi de l'e-reporting (vente B2B
internationale). Une même équipe doit donc maîtriser le change, les comptes intragroupe et les flux
déclaratifs.

## Objectifs

| # | Objectif | Indicateur | Cible |
|---|---|---|---|
| O1 | Intégrer la filiale au reporting mensuel du groupe | délai de remontée de la liasse en EUR | J+3 dès décembre 2026 |
| O2 | Fiabiliser la conversion et l'intragroupe | écart de conversion expliqué, écarts intragroupe inexpliqués | au centime près ; 0 au-delà de 1 EUR |
| O3 | Mettre l'émission en conformité | factures B2B domestiques émises hors plateforme agréée | 80 % en novembre (mesuré) → 0 % fin mars 2027 |
| O4 | Fiabiliser les données de facture | factures aux mentions obligatoires incomplètes | 18 sur 273 en novembre (mesuré) → 0 |
| O5 | Produire l'e-reporting sans ressaisie | lignes d'e-reporting produites par les contrôles | 100 % (31 lignes en novembre) |

## Périmètre

**Dans le périmètre** : les 3 sociétés françaises et la filiale britannique ; les processus
« réception d'une facture fournisseur », « émission d'une facture client » et « reporting mensuel de la
filiale » ; le plan de comptes groupe et la table de correspondance ; les données de facture et
d'e-reporting ; la conduite du changement des équipes comptables FR et UK.

**Hors périmètre** :
- le choix de la plateforme agréée, qui est un appel d'offres distinct (critères en annexe du journal de décisions) ;
- la paie et la fiscalité britanniques (VAT, Making Tax Digital), qui restent locales ;
- la consolidation statutaire annuelle et l'allocation du prix d'acquisition ;
- le remplacement du logiciel comptable britannique.

## Parties prenantes et RACI

R = réalise, A = approuve, C = consulté, I = informé.

| Livrable | DAF groupe | Référent projet finance | Comptables FR | Comptable UK | Contrôle de gestion | DSI / data | Achats |
|---|---|---|---|---|---|---|---|
| Note de cadrage | A | R | C | C | C | C | I |
| Table de correspondance des comptes | A | R | I | C | C | I | - |
| Règles de conversion (IAS 21) | A | R | I | C | C | I | - |
| Processus cibles (BPMN) | A | R | C | C | C | C | C |
| Spécifications fonctionnelles | I | R, A | C | C | C | C | C |
| Paramétrage plateforme agréée et ERP | I | C | C | - | - | R | I |
| Contrôles automatiques et recette | I | A | C | C | C | R | - |
| Formation et déploiement | A | R | C | C | I | C | C |

## Planning (décembre 2026 - mars 2027)

| Phase | Dates | Jalon |
|---|---|---|
| Cadrage, état des lieux | 1-11 décembre | note validée par la DAF |
| Spécifications, table de correspondance | 14-23 décembre | spécifications signées |
| Développement des contrôles, paramétrage | 4-22 janvier | recette rejouée sur novembre et décembre |
| Clôture de janvier en double run | 1-5 février | liasse UK produite par les deux circuits, écarts expliqués |
| Vague 1 émission : Démo Services | février | 100 % des factures de B via plateforme |
| Vague 2 : Démo Logistique | mars | idem, statut « Encaissée » transmis |
| Vague 3 : Démo Distribution (EDI, portail public) | mars | idem, fin du PDF par mail |

Les vagues commencent par la société qui a le moins de canaux. Le détail figure dans [08_DEPLOIEMENT.md](08_DEPLOIEMENT.md).

## Risques

| Risque | Probabilité | Impact | Parade |
|---|---|---|---|
| La filiale garde son taux budget (0,85) pour réévaluer ses dettes en euros | élevée (constaté) | écart intragroupe chaque mois | RG3, contrôle C5, formation UK, procédure en anglais |
| Nouveaux comptes britanniques créés sans prévenir le groupe | élevée (constaté : 7505) | montants en compte d'attente | contrôle C1 bloquant, propriétaire de la table nommé |
| Fichier clients sans SIREN fiable | moyenne | factures rejetées par la plateforme | contrôles F1 à F3 avant émission, reprise du fichier clients |
| Coupure : facture intragroupe reçue après la clôture | moyenne (constaté) | écart de rapprochement | contrôle C3 et provision pour facture non parvenue |
| Double envoi pendant la transition (PDF et plateforme) | moyenne (constaté : 1 cas) | double paiement ou double déclaration | contrôle F7, un seul canal par client et par vague |
| Indisponibilité de la plateforme au démarrage | faible | retard de facturation | procédure dégradée du guide DGFiP (juillet 2026) |

## Propositions à la DAF, au-delà de la demande

| # | Proposition | Gain attendu | Coût |
|---|---|---|---|
| P1 | Se servir de l'e-reporting d'acquisition comme **contrôle de coupure** : toute facture de la filiale déclarée sans être comptabilisée est signalée avant la clôture | la facture INV-U-1106 (12 710,70 EUR) aurait été provisionnée dès J+1 | nul : même source que C3 |
| P2 | **Contrôler les factures avant le dépôt**, pas après un rejet (D9) | les 18 factures incomplètes de novembre corrigées avant l'envoi, sans aller-retour ni retard d'encaissement | contrôles déjà écrits |
| P3 | Faire de la **table de correspondance** un référentiel versionné, au lieu de laisser chaque mois ses corrections dans un tableur | une décision prise une fois s'applique tous les mois | 1 jour de DSI (EV6) |
| P4 | Commencer la bascule par **Démo Services**, la société la plus simple, et pas par la mère | une première vague qui réussit, et un retour d'expérience pour les deux suivantes | aucun |
| P5 | Étudier l'**option pour l'assujetti unique à la TVA** entre les sociétés françaises | les flux entre membres sortiraient en principe du champ de la TVA (CGI art. 256 C), donc de la facture électronique | étude fiscale, à confier au fiscaliste |

## Sources

- DGFiP, *Foire aux questions, je découvre la facturation électronique*, version du 01/09/2026 :
  calendrier, quatre nouvelles mentions, e-reporting, données de paiement.
- DGFiP, *Facturation électronique : guide pratique de démarrage au 1er septembre 2026*, juillet 2026 :
  rejet et refus, régularisations, sanctions (CGI art. 1737 et 1788 D).
- FNFE-MPE, fiches sur le cycle de vie : quatre statuts obligatoires (déposée, rejetée, refusée, encaissée).
- IAS 21, *Effets des variations des cours des monnaies étrangères* : conversion des états financiers
  d'une activité à l'étranger (§ 39 et 40).
- BCE, taux de référence EUR/GBP, API data-api.ecb.europa.eu (série EXR.D.GBP.EUR.SP00.A).
