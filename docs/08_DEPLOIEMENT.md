# 08. Kit de déploiement

## Vagues d'émission (décision D10)

| Vague | Société | Factures B2B domestiques en novembre | Hors circuit | Pourquoi dans cet ordre | Critère de sortie |
|---|---|---|---|---|---|
| 1, février | Démo Services | 56 | 55 (PDF, papier) | un seul type de client ; mais l'ancien modèle de facture omet l'option pour les débits (F5) | 0 facture hors circuit pendant 2 semaines, 0 rejet non traité sous 48 h |
| 2, mars | Démo Logistique | 77 | 65 | prestations à l'encaissement : il faut transmettre le statut « Encaissée » | idem, et statut « Encaissée » transmis pour 100 % des encaissements |
| 3, mars | Démo Distribution | 115 | 78 | cumule EDI, portail public, caisse (B2C) et export | idem, fin du PDF par mail, e-reporting B2C sorti de la caisse |

Pendant chaque vague, un client reçoit ses factures par un seul canal. C'est la parade au doublon F7.

## Gouvernance et cohérence des pratiques entre équipes

| Instance | Rythme | Participants | Ce qui s'y décide |
|---|---|---|---|
| Comité de pilotage | mensuel, après la clôture | DAF, référent projet, DSI, contrôle de gestion | avancement des vagues, indicateurs, arbitrages ; décisions inscrites au journal (02) |
| Point clôture FR / UK | mensuel, J+2, 30 min, en anglais | comptable UK, comptables FR, contrôle de gestion | écarts intragroupe restants, nouveaux codes, coupure |
| Point hebdomadaire de déploiement | chaque semaine pendant une vague | référent projet, ADV de la société, DSI | rejets de la semaine et leurs causes, corrections de fiches clients |
| Revue des règles de gestion | trimestrielle | référent projet, équipe data, fiscal | évolution des textes, seuils, nouvelles règles |

Pour que les pratiques restent les mêmes d'une équipe à l'autre :

- **Une règle de gestion, un seul endroit.** Elle est écrite dans les [spécifications](06_SPECIFICATIONS.md), codée
  dans `groupe/` et testée. Une équipe qui veut une exception la demande, sans la coder dans son tableur.
- **Une demande d'évolution, un circuit.** La demande précise le besoin, la règle touchée et l'impact
  (grille du [03](03_MATRICE_IMPACTS.md)). Le référent projet l'instruit, puis le comité de pilotage décide.
- **Les mêmes contrôles pour tous.** Les sociétés françaises et la filiale passent les mêmes contrôles,
  avec les mêmes seuils (décision D7). Les écarts de pratiques constatés sont suivis dans le [02](02_ETAT_DES_LIEUX_ET_DECISIONS.md)
  jusqu'à leur fermeture.
- **Un vocabulaire commun FR / UK** : glossaire ci-dessous, repris dans le playbook.

| Français | English |
|---|---|
| balance générale | trial balance |
| compte d'attente | suspense account |
| écart de conversion | translation difference (OCI) |
| taux de clôture / taux moyen / taux historique | closing rate / average rate / historical rate |
| coupure | cut-off |
| facture non parvenue | accrual for invoices not yet received |
| rapprochement intragroupe | intercompany reconciliation |
| plateforme agréée | approved e-invoicing platform (PA) |

## Formation

| Public | Durée | Contenu | Support |
|---|---|---|---|
| ADV et comptables FR | 2 h | quatre nouvelles mentions, rejet ou refus, lire un statut, corriger avant de redéposer | guide d'une page ci-dessous |
| Acheteurs et valideurs | 1 h | valider dans l'outil, refuser avec motif, mettre en litige | BPMN [réception d'une facture](../bpmn/reception_facture.png) |
| Comptable de la filiale UK | 2 h, en anglais | réévaluation au taux de clôture, nouveaux codes, coupure intragroupe | [playbook EN](09_UK_PLAYBOOK_EN.md) |
| Contrôle de gestion | 1 h | lire `resume_2026-11.json`, expliquer l'écart de conversion, mettre à jour la table | spécifications RG1 à RG4 |

## Guide d'une page : émettre une facture conforme

1. **Le client a-t-il un SIREN ?** Il est obligatoire pour une entreprise française. Le SIREN sert à
   trouver la plateforme du client dans l'annuaire. Sans SIREN, la facture ne part pas.
2. **Le numéro de TVA du client correspond-il à son SIREN ?** L'outil le vérifie (F3).
3. **Catégorie** : livraison de biens, prestation de services, ou les deux.
4. **Démo Services** : la mention « option pour le paiement de la taxe d'après les débits » figure sur
   chaque facture.
5. **Livraison ailleurs ?** Indiquez l'adresse de livraison.
6. **Client étranger ou particulier ?** Pas de facture électronique : la facture part comme avant. Les
   données partent en e-reporting, automatiquement.
7. **Facture rejetée** : la plateforme dit pourquoi. Corrigez et redéposez la même facture, sans en
   créer une nouvelle.
8. **Facture refusée par le client** : c'est définitif. Lisez le motif, puis faites un avoir ou une
   nouvelle facture, selon le cas.
9. **Un PDF reçu par mail** : il se traite et se paie, mais il est signalé au fournisseur (guide DGFiP,
   juillet 2026). Ne le saisissez pas deux fois s'il arrive aussi par la plateforme.

## Indicateurs suivis chaque semaine pendant le déploiement

| Indicateur | Novembre (avant) | Cible |
|---|---|---|
| Factures B2B domestiques hors circuit | 198 / 248 (80 %) | 0 |
| Factures aux mentions incomplètes | 18 / 273 | 0 |
| Doublons | 1 | 0 |
| Comptes britanniques sans correspondance | 1 | 0 à la clôture |
| Écart de conversion inexpliqué | 0,01 EUR (arrondis) | ≤ 0,05 EUR |
| Écarts intragroupe inexpliqués > 1 EUR | 0 (2 écarts, tous expliqués) | 0 |
