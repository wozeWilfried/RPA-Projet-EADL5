# CamDistrib-Bot – TP RPA UiPath

Robots UiPath (Windows, VB.NET) pour **CamDistrib SA** : consolidation des ventes, rapports, e-mails, relances clients, déclencheurs, OCR de factures et rapprochement Mobile Money.

## État d'avancement

| Ex. | Workflow | État |
|---|---|---|
| 1 | `Framework/InitConfig.xaml` | Réalisé |
| 2 | `Ventes/LireVentes.xaml` | Réalisé (nettoyage, 2 rejets, normalisation des agences) |
| 3 | `Ventes/ConsoliderVentes.xaml` | Réalisé (rapport Excel : Detail, Synthese, Rejets) |
| 4 | `Rapports/GenererRapportTxt.xaml` | Réalisé (rapport TXT + journal) |
| 5 | `Mail/EnvoyerRapport.xaml`, `Mail/RelancerClients.xaml` | Réalisés, envoi via Get Credential (asset SMTP à créer) |
| 6 | `Web/ExtraireCatalogue.xaml`, `Web/TestConnexionHeroku.xaml` | **À compléter** (automatisation web non faite) |
| 7 | `Main.xaml` avec `in_Mode` (COMPLET, VENTES, RELANCE) | Prêt, triggers Orchestrator à configurer |
| 8 | `Evenements/SurveillerDepotCommandes.xaml`, `TraiterCommande.xaml` | **Partiel** (Trigger Scope à ajouter) |
| 9 | `OCR/ExtraireFactures.xaml` | **À compléter** (OCR et Regex non faits) |
| 10 | `Rapprochement/RapprocherMoMo.xaml` | Logique réalisée, alerte e-mail Finances non implémentée |
| 11–14 | Robustesse, Dispatcher/Performer, bonus | Non réalisés |

## Lancer le projet

1. Ouvrir `project.json` dans UiPath Studio (paquets : Excel, Mail, PDF, System, UIAutomation).
2. Dans `Config/Config.xlsx`, remplacer les adresses par une adresse de test. Garder `ModeTest = True`.
3. **Aucun mot de passe dans le projet** : créer l'asset Credential `CamDistrib_SMTP` (ou utiliser Get Secure Credential) avec un mot de passe d'application.
4. Lancer `Main.xaml` avec l'argument `in_Mode` :
   - `COMPLET` : ventes, rapport, e-mail, relances ;
   - `VENTES` : consolidation, rapports et e-mail du rapport ;
   - `RELANCE` : relances clients seulement.

Sorties attendues dans `Data/Output/` : `Rapport_Ventes_2026-10.xlsx` et `.txt`, `Relances_<date>.xlsx`, `journal_robot.txt`.

Résultats attendus sur les données fournies : 107 ventes valides, 2 rejets, CA total 21 044 300 FCFA, agences en alerte Douala-Akwa et Yaoundé-Mvan, 8 clients relancés.

## Organisation

`Main.xaml`, `Framework/`, `Ventes/`, `Rapports/`, `Mail/`, `Web/`, `Evenements/`, `OCR/`, `Rapprochement/`, `Config/`, `Data/`, `Modeles/`, `Exemples_A_Deposer/`.

## Conventions

Arguments `in_` / `out_` / `io_`, variables en PascalCase, Log Message Info au début de chaque workflow, aucune valeur écrite en dur : tout vient de `in_Config`.
