# 04. Processus comptables à déployer et étapes automatisables

Les trois processus cibles sont formalisés en BPMN 2.0 dans `bpmn/`. Le fichier `.bpmn` est ouvrable dans
bpmn.io ou Camunda Modeler, et chaque processus est aussi rendu en PNG et en SVG. Une seule convention
de lecture : une **tâche à engrenage** est automatisée par les contrôles du projet, une **tâche à
silhouette** reste une décision humaine.

| Processus | Schéma | Acteurs (couloirs) |
|---|---|---|
| P1. Émission d'une facture client et e-reporting | [emission_facture.png](../bpmn/emission_facture.png) | ADV, contrôles automatiques, plateforme agréée, comptabilité clients |
| P2. Réception d'une facture fournisseur | [reception_facture.png](../bpmn/reception_facture.png) | plateforme agréée, contrôles automatiques, comptabilité fournisseurs, acheteur |
| P3. Reporting mensuel de la filiale britannique | [reporting_filiale_uk.png](../bpmn/reporting_filiale_uk.png) | comptable UK, contrôles automatiques, contrôle de gestion, consolidation |

## Grille d'automatisation

Pour chaque étape, la grille indique comment elle se fait aujourd'hui (état des lieux), si elle est
automatisable et pourquoi, et où elle est réalisée dans le projet. Une étape est automatisée quand la
règle est entièrement écrite et que les données d'entrée sont fiables. Elle reste humaine quand elle
demande un jugement ou engage la société.

| Processus | Étape | Aujourd'hui | Automatisable ? | Critère | Dans le projet |
|---|---|---|---|---|---|
| P1 | Créer la facture | ERP, saisie ADV | non | engage la société envers son client | - |
| P1 | Contrôler les mentions obligatoires et les doublons | aucun contrôle ; la plateforme rejetterait | **oui** | règles écrites (CGI ann. II art. 242 nonies A) | F1 à F7, `controles_factures()` |
| P1 | Choisir le circuit (facture électronique, e-reporting) | sans objet avant la réforme | **oui** | dépend du pays et du type de client, deux champs fiables | RG7, `flux()` |
| P1 | Préparer l'e-reporting | sans objet | **oui** | sous-ensemble des données de facture | `e_reporting()` |
| P1 | Corriger une facture rejetée | sans objet | non | cause à comprendre ; corriger la même facture | guide d'une page, § 7 |
| P1 | Statut « Encaissée » | sans objet | **oui**, à partir du lettrage | TVA à l'encaissement : règle écrite | RG8 (repérage des factures concernées) |
| P2 | Contrôle de format et d'adressage | sans objet | **oui** (fait par la plateforme) | norme du socle | hors projet (plateforme) |
| P2 | Rapprochement commande / réception / facture | manuel | **oui** | trois montants à comparer, tolérance définie | spécifié, non codé (données d'achat absentes du jeu) |
| P2 | Accepter, refuser ou mettre en litige | mail | non | jugement de l'acheteur ; un refus est définitif | - |
| P3 | Réévaluer les soldes en EUR chez la filiale | taux budget | non chez la filiale (logiciel local) ; **contrôlé** côté groupe | - | C5 |
| P3 | Contrôler la correspondance des comptes | aucun | **oui** | table de référence | C1, RG1 |
| P3 | Choisir le compte groupe d'un nouveau code | aucun | non | jugement comptable | décision tracée (journal D5) |
| P3 | Convertir et expliquer l'écart de conversion | tableur | **oui** | IAS 21 et taux BCE : calcul déterministe | RG2, RG3, C2 |
| P3 | Rapprocher l'intragroupe | pointage ligne à ligne | **oui** | même pièce des deux côtés | RG4, C3, C4 |
| P3 | Arbitrer un écart inexpliqué | mail | non | deux équipes, une décision | - |
| P3 | Produire la liasse en EUR au plan groupe | tableur | **oui** | correspondance + conversion | `sorties/liasse_filiale_uk_2026-11.csv` |

**Bilan** : sur 16 étapes, 10 sont automatisables et le projet en réalise 8. Les deux autres sont
le contrôle de format, fait par la plateforme, et le rapprochement à trois voies des achats : il est
spécifié, mais il attend les données d'achat. Sur les 6 étapes humaines, 5 sont des décisions :
engager la société, corriger, refuser, choisir un compte, arbitrer. La sixième est la réévaluation chez
la filiale. Elle reste dans le logiciel local, mais le contrôle C5 la vérifie chaque mois.

## Ce qui change pour les équipes

| Équipe | Avant | Après |
|---|---|---|
| ADV | facture en PDF envoyée par mail | facture contrôlée avant le dépôt ; correction de la fiche client si F1 à F3 |
| Acheteurs | validation par mail | validation, refus motivé ou litige dans l'outil, avec un statut visible du fournisseur |
| Comptabilité clients | lettrage | le lettrage déclenche le statut « Encaissée » des prestations |
| Comptable UK | balance envoyée telle quelle | réévaluation au taux de clôture avant l'envoi, nouveaux codes annoncés |
| Contrôle de gestion | conversion et pointage dans un tableur | lecture du rapport des contrôles, arbitrage des seuls écarts inexpliqués |
