# 06. Spécifications fonctionnelles

Les besoins ([05](05_BESOINS_ET_REGLES_DE_GESTION.md)) y sont traduits en **règles de gestion** (RG1 à RG9)
et en évolutions des outils (EV1 à EV6). Chaque règle se traduit en code. Le code de référence se trouve dans `groupe/` : `referentiel.py` pour les
tables, `controles.py` pour les règles. Chaque règle a ses critères d'acceptation, rejoués par
`tests/test_recette.py` à chaque push (CI).

## Partie A : intégration de la filiale britannique

### RG1. Correspondance des comptes

- **Entrée** : la trial balance de la filiale (`nominal_code, name, debit_gbp, credit_gbp`) à chaque fin de mois.
- **Règle** : chaque code britannique a un compte groupe et, s'il s'agit d'un flux intragroupe, une
  société partenaire (`CORRESPONDANCE_UK`). Un code absent de la table va au compte d'attente 471000.
- **Contrôle C1** (bloquant pour la validation, pas pour la production de la liasse) : liste des codes
  sans correspondance, avec leur solde.
- **Propriétaire de la table** : le contrôle de gestion groupe. La filiale signale tout nouveau code
  avant de l'utiliser (playbook EN, § 3).
- *Acceptation* : en novembre, C1 signale 7505 *Software subscriptions* (1 240,00 GBP) et rien d'autre.

### RG2. Taux de change

- **Source** : taux de référence de la BCE, livres pour 1 euro (`data/bce/eur_gbp_quotidien.csv`).
- **Taux du jour** : la dernière cotation publiée à la date ou avant (week-end et jours fériés TARGET).
- **Taux moyen du mois** : moyenne arithmétique des cotations publiées dans le mois.
- *Acceptation* : le taux du dimanche 29/11/2026 est celui du vendredi 27/11.

| Taux (GBP pour 1 EUR) | Valeur |
|---|---|
| Historique, rachat du 01/10/2026 | 0,85373 |
| Moyen d'octobre 2026 | 0,84282 |
| Moyen de novembre 2026 | 0,83532 |
| Clôture du 30/11/2026 | 0,83490 |

### RG3. Conversion (IAS 21)

| Nature du compte britannique | Taux appliqué |
|---|---|
| Bilan (BS) | clôture |
| Capitaux propres à l'acquisition (EQ) | historique |
| Résultat (PL) | moyen de chaque mois, appliqué au mouvement du mois |

Le solde qui reste après conversion est l'**écart de conversion**, porté au compte 107000. La règle le
recalcule par sa décomposition :

- capitaux propres à l'acquisition × (1/clôture − 1/historique) ;
- plus, pour chaque mois, résultat du mois × (1/clôture − 1/moyen du mois).

**Contrôle C2** (bloquant) : écart constaté = écart décomposé, avec une tolérance de 0,05 EUR pour les
arrondis de ligne. Chaque balance doit aussi être équilibrée.

*Acceptation (novembre)* :

| Composante | EUR |
|---|---|
| Capitaux propres à l'acquisition (983 000 GBP) | 25 968,62 |
| Résultat d'octobre (19 229,62 GBP) | 216,47 |
| Résultat de novembre (58 169,02 GBP) | 34,79 |
| **Écart décomposé** | **26 219,88** |
| Écart constaté dans la liasse | 26 219,87 (gain, crédit du 107000) |

### RG4. Rapprochements intragroupe

Chaque flux avec la filiale se lit des deux côtés, en EUR au taux de clôture. L'écart est décomposé en
causes connues. Ce qui reste au-delà de 1 EUR (décision D7) fait échouer le rapprochement.

| Contrôle | Règle | Cas de novembre |
|---|---|---|
| C3 | une facture émise par U est absente du FEC de A (coupure) | INV-U-1106, 10 612,16 GBP, soit 12 710,70 EUR |
| C4 | une ligne fournisseur en devise est saisie sans `Montantdevise` / `Idevise` | INV-U-1103 : impossible à réévaluer automatiquement |
| C5 | un solde en EUR chez U n'est pas réévalué au taux de clôture | FS-M-202611 : 4 250 GBP au lieu de 4 174,50 GBP, 90,43 EUR d'écart |

*Acceptation* : créance de U sur A, écart de 12 706,51 EUR = 12 710,70 (coupure) − 4,19 (dette en GBP de A
non réévaluée) ; reste 0,00. Dette de U envers M : écart de 90,43 EUR, entièrement expliqué par C5.

## Partie B : facture électronique et e-reporting (sociétés françaises)

### RG5. Mentions obligatoires depuis le 01/09/2026

Ces contrôles s'appliquent aux factures qui passent par une plateforme agréée (RG7). Ils tournent avant
le dépôt (décision D9).

| Contrôle | Mention (CGI ann. II, art. 242 nonies A) | Règle |
|---|---|---|
| F1 | SIREN du client | présent |
| F2 | SIREN du client | 9 chiffres, clé de Luhn valide |
| F3 | numéro de TVA du client | égal à FR + (12 + 3 × (SIREN mod 97)) mod 97 + SIREN |
| F4 | catégorie de l'opération | LB (livraison de biens), PS (prestation de services) ou LBPS (les deux) |
| F5 | option pour le paiement de la TVA d'après les débits | mentionnée si la société a opté (Démo Services) |
| F6 | adresse de livraison | mentionnée si elle diffère de l'adresse de facturation |

### RG6. Doublons

**F7** : deux factures de la même société, au même client, à la même date et pour le même montant HT
sont des doublons présumés. La seconde est bloquée.

### RG7. Classement de chaque facture dans son flux

| Client | Flux | Granularité |
|---|---|---|
| entreprise française assujettie, y compris une société du groupe (D8) | facture électronique B2B, plateforme agréée | facture |
| entité publique | facture électronique (même cadre depuis le 01/09/2026) | facture |
| client établi à l'étranger, y compris la filiale britannique | e-reporting B2B international | facture par facture |
| particulier | e-reporting B2C | total par jour |
| facture reçue d'un prestataire étranger (Démo Freight Ltd) | e-reporting d'acquisition | facture par facture |

Une opération hors du champ de la TVA ne fait l'objet ni d'une facture électronique ni d'un e-reporting
(FAQ DGFiP 7.2). Le rythme de transmission suit le régime de TVA : trois fois par mois au régime réel
normal mensuel (FAQ 9.3).

### RG8. Données de paiement

Les données de paiement sont transmises seulement si la TVA est exigible à l'encaissement (FAQ DGFiP 10.1) :

- pour une prestation de services, si la société n'a pas opté pour les débits et si le client n'autoliquide pas ;
- si la facture est électronique : par le statut « Encaissée » (date et montant encaissé par taux de TVA) ;
- si l'opération relève de l'e-reporting : par un flux de paiement dédié.

*Acceptation* : aucune donnée de paiement pour Démo Services (option pour les débits) ni pour les clients
étrangers (autoliquidation). Toutes les prestations domestiques de Démo Logistique en ont une.

### RG9. Canal

Une facture électronique B2B émise par PDF, par mail ou sur papier est **hors circuit**. Elle est comptée
pour piloter les vagues. Ce n'est pas une anomalie de données : en novembre, 198 sur 248.

### Statuts du cycle de vie

Seuls quatre statuts remontent obligatoirement à l'administration : **déposée, rejetée, refusée,
encaissée**. Les autres (en litige, approuvée, mise en paiement…) servent la relation entre fournisseur
et client.

- Un **rejet** est le fait de la plateforme : facture non conforme. On la corrige, puis on la redépose.
- Un **refus** est le fait du client : motif obligatoire, refus définitif.
- Un litige ne vaut pas refus. Il se règle par un avoir.

## Évolutions des outils

Ce que chaque outil doit changer pour appliquer les règles. Ces évolutions sont rédigées pour la DSI et
l'éditeur, avec des critères d'acceptation.

| # | Outil | Évolution | Règle | Critère d'acceptation |
|---|---|---|---|---|
| EV1 | ERP, fiche client | Champs `SIREN` (obligatoire si client français assujetti) et `TVA intracommunautaire`, calculée à partir du SIREN et non saisie ; champ `type de client` (entreprise, public, particulier) et `pays` | RG5, RG7 | impossible d'enregistrer un client français assujetti sans SIREN valide (clé de Luhn) |
| EV2 | ERP, modèle de facture | Nouvelles zones : catégorie de l'opération (LB, PS, LBPS) déduite de l'article, mention d'option pour les débits par société, adresse de livraison si différente | RG5 | les 3 modèles de facture (M, A, B) portent les zones ; le modèle de B porte la mention débits |
| EV3 | ERP → contrôles → plateforme | Les contrôles F1 à F7 tournent avant le dépôt. Une facture en anomalie reste en brouillon, avec son motif | RG5, RG6, D9 | une facture sans SIREN ne part pas ; le motif est visible par l'ADV |
| EV4 | ERP, comptabilité clients | Le lettrage d'une prestation de A déclenche l'envoi du statut « Encaissée » (date, montant par taux de TVA) | RG8 | 100 % des encaissements de prestations domestiques de A produisent un statut |
| EV5 | Saisie des achats en devise | `Montantdevise` et `Idevise` obligatoires quand le fournisseur facture dans une autre devise que l'EUR | RG4 (C4) | impossible de valider une pièce d'un fournisseur en GBP sans devise |
| EV6 | Référentiel groupe | Table de correspondance UK → groupe versionnée, avec date d'effet, modifiée seulement par le contrôle de gestion | RG1, D1 | toute modification est tracée (qui, quand, pourquoi) |

## Sorties produites

| Fichier (`sorties/`) | Contenu |
|---|---|
| `liasse_filiale_uk_2026-11.csv` | chaque code britannique, son compte groupe, le taux appliqué, le solde en GBP et en EUR, l'écart de conversion |
| `factures_controlees_2026-11.csv` | les 273 factures, leur flux, leurs anomalies, leurs données de paiement et leur canal |
| `e_reporting_2026-11.csv` | les 31 lignes à transmettre |
| `resume_2026-11.json` | taux, écart de conversion décomposé, rapprochements, contrôles |
