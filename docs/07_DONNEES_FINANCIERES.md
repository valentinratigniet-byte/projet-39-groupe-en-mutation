# 07. Fiabiliser les données financières avec l'équipe data

La finance définit **ce qui est juste** : la règle, le seuil, le propriétaire de la donnée. L'équipe data
définit **comment c'est garanti** : le format, le contrôle automatique, l'alerte, l'historique. Ce
document est l'accord entre les deux équipes.

## Rôles

| Rôle | Qui | Responsabilité |
|---|---|---|
| Propriétaire de la donnée | le métier qui la produit (tableau ci-dessous) | exactitude, correction à la source |
| Référent projet finance | DAF | règles de gestion, seuils, arbitrage des écarts, recette |
| Équipe data | DSI | contrats de format, exécution des contrôles, historique, alertes, CI |
| Utilisateur | contrôle de gestion, consolidation | lecture des sorties ; signale toute anomalie au propriétaire, jamais de correction dans la sortie |

## Contrats de données (contrôlés par `verifier_contrats()`)

Un fichier qui ne respecte pas son contrat est **refusé** : les contrôles ne tournent pas sur une donnée
mal formée. Le contrat porte sur le nom du fichier, la liste et l'ordre des colonnes, et la présence du
fichier du mois.

| Fichier | Propriétaire | Fréquence, échéance | Colonnes | Règles de contenu |
|---|---|---|---|---|
| `filiale_uk/trial_balance_AAAA-MM-JJ.csv` | comptable UK | mensuelle, J+1 17 h | `nominal_code, name, debit_gbp, credit_gbp` | équilibrée (C2) ; chaque code dans la table de correspondance (C1) ; soldes en EUR réévalués avant envoi (C5) |
| `intragroupe/U_factures_vers_A_AAAA-MM.csv` | comptable UK | mensuelle, J+1 | `invoice_ref, invoice_date, amount_gbp` | une ligne par facture émise dans le mois |
| `intragroupe/A_FEC_extrait_….csv` | comptable de Démo Logistique | mensuelle, J+1 | les 18 colonnes du FEC (LPF art. A47 A-1) | `Montantdevise` et `Idevise` renseignés pour une pièce en devise (C4) |
| `intragroupe/M_frais_siege_vers_U_AAAA-MM.csv` | comptable de Démo Distribution | mensuelle, J+1 | `piece, date, montant_eur, comptabilise_par_U_gbp` | montant facturé en EUR |
| `factures/factures_emises_AAAA-MM.csv` | ADV de chaque société | au fil de l'eau, avant dépôt | 18 colonnes (dictionnaire ci-dessous) | F1 à F7 |
| `factures/factures_recues_etranger_AAAA-MM.csv` | comptabilité fournisseurs | mensuelle | `numero, societe, fournisseur, fournisseur_pays, date, montant, devise, intragroupe` | source de l'e-reporting d'acquisition |
| `bce/eur_gbp_quotidien.csv` | équipe data (source BCE) | quotidienne | `date, gbp_pour_1_eur` | une cotation par jour ouvré TARGET ; jamais de saisie manuelle |

## Dictionnaire des données de facture

| Colonne | Signification | Valeurs | Règle |
|---|---|---|---|
| `numero` | numéro de facture | `<société>-AAMM-nnnn` | unique, chronologique |
| `societe` | société émettrice | M, A, B | - |
| `client_type` | nature du client | entreprise, public, particulier | détermine le flux (RG7) |
| `client_pays` | pays d'établissement du client | code ISO 3166 | ≠ FR → e-reporting international |
| `client_siren` | SIREN du client | 9 chiffres | obligatoire pour une entreprise française (F1), clé de Luhn (F2) |
| `client_tva` | numéro de TVA intracommunautaire | FR + clé + SIREN | cohérent avec le SIREN (F3) |
| `categorie_operation` | catégorie de l'opération | LB, PS, LBPS | obligatoire (F4) |
| `option_debits_mentionnee` | mention d'option pour les débits | 0 / 1 | 1 pour Démo Services (F5) |
| `livraison_adresse_differente` | livraison ailleurs qu'à l'adresse de facturation | 0 / 1 | - |
| `mention_adresse_livraison` | adresse de livraison portée sur la facture | 0 / 1 | 1 si la colonne précédente vaut 1 (F6) |
| `montant_ht`, `tva` | montants | EUR, 2 décimales | - |
| `canal` | canal d'envoi | edi, pdf_mail, papier, portail_public, caisse | hors circuit si B2B domestique et ni edi ni portail (RG9) |
| `intragroupe` | société du groupe destinataire | M, A, B, U ou vide | - |

## Indicateurs de qualité suivis chaque mois

| Indicateur | Novembre 2026 | Seuil d'alerte |
|---|---|---|
| Contrats respectés (fichiers du mois reçus, colonnes conformes) | 7 sur 7 (9 fichiers) | < 7 à J+1 17 h |
| Codes britanniques sans correspondance | 1 | > 0 à la validation |
| Écart de conversion inexpliqué | 0,01 EUR | > 0,05 EUR |
| Écarts intragroupe inexpliqués | 0 EUR | > 1 EUR par flux |
| Lignes du FEC en devise sans devise renseignée | 1 sur 5 | > 0 |
| Factures aux mentions incomplètes | 18 sur 273 | > 0 avant dépôt |
| Taux BCE manquants sur un jour ouvré | 0 | > 0 |

## Garanties techniques

- **Rejouable** : les données publiées sont régénérées en CI à chaque push et doivent redonner exactement
  les mêmes fichiers.
- **Testé** : la recette (`tests/test_recette.py`) vérifie que les 23 anomalies injectées sont trouvées,
  sans faux positif, et qu'un fichier hors contrat est refusé.
- **Pas de correction dans les sorties** : une anomalie se corrige chez le propriétaire de la donnée.
  Les contrôles tournent ensuite de nouveau.
