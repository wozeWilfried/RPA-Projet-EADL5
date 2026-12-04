# CamDistrib-Bot – TP RPA UiPath (Dr NKONJOH NGOMADE Armel)

Robots UiPath de **CamDistrib SA** (Ebolowa, 6 agences). Projet **Windows / VB.NET**, Studio 2026.0.

Ils automatisent la consolidation des ventes, les rapports TXT et Excel, les e-mails, l'extraction web, les déclencheurs (planification et événements), l'OCR des factures et le rapprochement Mobile Money.

> Sigles utilisés : **RPA** = Robotic Process Automation (automatisation robotisée des processus) ; **OCR** = Optical Character Recognition (reconnaissance optique de caractères) ; **SMTP** / **IMAP** = protocoles d'envoi / de lecture d'e-mails ; **LINQ** = Language-Integrated Query (requêtes intégrées à VB.NET) ; **REFramework** = Robotic Enterprise Framework (modèle UiPath de processus transactionnel) ; **GEH** = Global Exception Handler (gestionnaire global d'exceptions) ; **BRE** = BusinessRuleException (exception métier) ; **HT / TVA / TTC** = hors taxes / taxe sur la valeur ajoutée / toutes taxes comprises ; **MoMo** = Mobile Money.

---

## 1. Architecture

```
CamDistribBot/
├── Main.xaml                         Orchestrateur (argument in_Mode)                       Partie A + C
├── GlobalExceptionHandler.xaml       Gestionnaire global d'exceptions                       Ex. 11
├── Framework/
│   ├── InitConfig.xaml               Config.xlsx → Dictionary(Of String, Object)            Ex. 1
│   ├── EcrireJournal.xaml            Append Line horodaté dans journal_robot.txt            Ex. 4.5
│   ├── GetCredential.xaml            Asset Orchestrator → repli saisie masquée        Sécurité
│   ├── EnvoyerEmail.xaml             SMTP StartTLS + Retry Scope + ModeTest                 Ex. 5, 11
│   └── GererErreurSysteme.xaml       Capture d'écran + e-mail à l'administrateur            Ex. 11
├── Ventes/LireVentes.xaml            Lecture + nettoyage + rejets                           Ex. 2
├── Ventes/ConsoliderVentes.xaml      Synthèse LINQ + rapport Excel 3 onglets                Ex. 3
├── Rapports/GenererRapportTxt.xaml   Rapport TXT depuis le modèle                           Ex. 4
├── Mail/EnvoyerRapport.xaml          E-mail HTML au DG + 2 pièces jointes                   Ex. 5.a
├── Mail/RelancerClients.xaml         Relances personnalisées + Relances_<date>.xlsx         Ex. 5.b
├── Web/ExtraireCatalogue.xaml        saucedemo : connexion sécurisée, extraction, e-mail    Ex. 6
├── Web/TesterConnexion.xaml          herokuapp : échec puis succès de connexion             Ex. 6.b
├── Web/RPAChallenge.xaml             RPA Challenge 10 formulaires                           Ex. 13
├── Evenements/SurveillerDepot.xaml   Trigger Scope + File Change Trigger (point d'entrée)   Ex. 8.a
├── Evenements/TraiterCommande.xaml   Accepté / bloqué, accusé, e-mail, déplacement          Ex. 8.a
├── Evenements/RepondreDemandeRapport.xaml  E-mail [RAPPORT] → renvoi du rapport          Ex. 8.b
├── OCR/ExtraireFactures.xaml         Boucle sur les factures + Regex + contrôle TVA         Ex. 9
├── OCR/OcrImage.xaml                 PNG → PDF temporaire → Read PDF With OCR (Tesseract)   Ex. 9
├── OCR/OcrPdf.xaml                   Read PDF Text, sinon Read PDF With OCR (Tesseract)     Ex. 9
├── Rapprochement/RapprocherMoMo.xaml Full join + statuts + alerte Finances                  Ex. 10
├── Relances/DispatcherRelances.xaml  Alimentation de la file CamDistrib_Relances            Ex. 12
├── Relances/CamDistribBot_Performer.zip    Projet Performer basé sur le REFramework         Ex. 12
├── Config/ Data/ Modeles/ Exemples_A_Deposer/   Fichiers fournis (Config.xlsx enrichi)
└── project.json                      4 points d'entrée + GEH enregistré
```

Conventions appliquées : un workflow = une responsabilité. Les arguments sont préfixés `in_` / `out_` et les variables sont typées en PascalCase (`dtVentes`, `strCheminRapport`). Chaque workflow commence par un **Log Message Info**. Aucun chemin ni seuil n'est écrit en dur : tout vient de `Config.xlsx`.

### Modes de `Main.xaml` (argument `in_Mode`)

| Mode | Contenu | Usage |
|---|---|---|
| `COMPLET` (défaut) | Ex. 2 → 6, 6.b, 9, 10 | Exécution manuelle complète |
| `VENTES` | Ex. 2, 3, 4, 5.a | Trigger **Rapport_Mensuel** |
| `RELANCE` | Ex. 5.b | Trigger **Relances_Hebdo** |
| `WEB` / `OCR` / `MOMO` / `CHALLENGE` | Ex. 6 et 6.b / 9 / 10 / 13 | Tests ciblés |

Chaque étape est isolée dans un **Try Catch**. Une **BusinessRuleException** (donnée invalide) est journalisée et le robot continue. Une **System.Exception** (application indisponible) déclenche une capture d'écran et un e-mail à l'administrateur, puis le robot passe à l'étape suivante. La connexion web (3 tentatives, 5 s) et l'envoi SMTP (2 tentatives, 5 s) sont protégés par un **Retry Scope**.

---

## 2. Mise en route

1. Ouvrir le projet dans Studio. Les paquets (System 26.2.6, UIAutomation 26.10.4, Excel 3.5.1, Mail 2.8.10, PDF 4.3.0) sont restaurés automatiquement.
2. Dans `Config/Config.xlsx` (onglet Settings), remplacer les adresses e-mail (`MailDestinataireDG`, `MailCopie`, `MailAdmin`, `MailFinances`, `MailCommercial`) par vos propres adresses de test : les valeurs actuelles sont celles de l'auteur ou des adresses `@example.com`. Avec `ModeTest = True`, tous les e-mails sont redirigés vers `MailDestinataireDG`. Les lignes surlignées en vert sont les paramètres ajoutés pour ce projet.
3. Créer les **Assets Credential** dans Orchestrator : `CamDistrib_SMTP` (adresse Gmail + mot de passe d'application), `CamDistrib_Boutique` (standard_user / secret_sauce), `CamDistrib_LoginTest` (tomsmith / SuperSecretPassword!). Indiquer le dossier Orchestrator qui contient ces Assets dans la clé `DossierOrchestrator` de `Config.xlsx`. Si cette clé est vide (ou l'Asset introuvable), `GetCredential.xaml` demande l'identifiant et le mot de passe dans une fenêtre de saisie masquée (Input Dialog) ; le mot de passe est aussitôt converti en SecureString et n'est demandé qu'une fois par exécution. Aucun mot de passe n'est écrit en clair dans un workflow.
4. Navigateur : **Edge** avec l'extension UiPath. Pour utiliser Chrome, changer le *Browser type* des activités Use Application/Browser.
5. Lancer le projet avec **F5** (Déboguer) ou **Ctrl+F5** (Exécuter), qui démarrent toujours `Main.xaml` ; F6 ne lance que le fichier ouvert. Les résultats arrivent dans `Data/Output/`.

---

## 3. Résultats attendus (calculés à partir des fichiers fournis)

### Ex. 2 – les 3 anomalies volontaires

| Vente | Anomalie | Traitement | Pourquoi |
|---|---|---|---|
| V2026-0011 | Quantité = 0 | **Rejetée** (« Quantité <= 0 ») | Une vente sans quantité n'a pas de chiffre d'affaires |
| V2026-0026 | Prix unitaire vide | **Rejetée** (« Prix unitaire vide ») | Impossible de calculer le montant |
| V2026-0041 | Agence « ` douala-akwa ` » | **Corrigée** en « Douala-Akwa » | Espaces et casse : l'agence existe bien dans l'onglet Agences |

On obtient donc **107 ventes valides** et **2 rejets**.

### Ex. 3 – onglet Synthese (seuil d'alerte : 60 %)

| Agence | Responsable | Ventes | CA (FCFA) | Objectif | Taux | Alerte |
|---|---|---:|---:|---:|---:|:---:|
| Douala-Akwa | Mme EKANE Solange | 16 | 2 552 850 | 6 000 000 | 42,5 % | **OUI** |
| Yaoundé-Mvan | M. ATANGANA Paul | 17 | 2 811 300 | 5 500 000 | 51,1 % | **OUI** |
| Ebolowa | M. ZE NDONG Hervé | 25 | 4 504 650 | 2 500 000 | 180,2 % | NON |
| Bafoussam | Mme TCHOUPO Linda | 22 | 5 401 550 | 3 000 000 | 180,1 % | NON |
| Garoua | M. ALIOU Bouba | 21 | 3 883 150 | 2 800 000 | 138,7 % | NON |
| Kribi | Mme NGO BATANG Ruth | 6 | 1 890 800 | 2 000 000 | 94,5 % | NON |
| **Total** | | **107** | **21 044 300** | | | |

La meilleure agence est **Bafoussam**.

### Ex. 5.b – relances (seuil : 250 000 FCFA)

8 clients sont relancés : CL003 (1 250 000), CL006 (890 000), CL008 (320 000), CL011 (450 000), CL012 (450 000), CL013 (320 000), CL014 (320 000) et CL015 (1 250 000).

### Ex. 8.a – bons de commande

- **BC-2026-0451** (CL004, impayé de 75 000) → **ACCEPTÉ**
- **BC-2026-0452** (CL003, impayé de 1 250 000) → **BLOQUÉ**

### Ex. 9 – factures (résultats attendus avec Tesseract)

| Fichier | Fournisseur | N° | Date | HT | TVA | TTC | Statut |
|---|---|---|---|---:|---:|---:|---|
| Facture_01 (PNG) | SOCAPALM Distribution | FAC-2026-1037 | 22/10/2026 | 2 607 850 | 502 011 | 3 109 861 | OK |
| Facture_02 (PNG) | Brasseries & Boissons du Sud | FAC-2026-1074 | 26/10/2026 | 551 200 | 106 106 | 657 306 | OK |
| Facture_03 (PNG) | SODECOTON Négoce | FAC-2026-1111 | 18/10/2026 | 1 098 800 | 211 519 | 1 310 319 | OK |
| Facture_04 (PDF) | Moulins du Littoral SA | FAC-2026-1148 | 04/10/2026 | 617 700 | 118 907 | 736 607 | OK |

Constat important : avec Tesseract, les **motifs Regex de l'énoncé ne trouvent ni la TVA ni le Net TTC**. Tesseract lit le tableau colonne par colonne, si bien que les montants « 502 011 FCFA » et « 3 109 861 FCFA » se retrouvent plusieurs lignes après leur libellé.

Le workflow tente donc d'abord le motif avec libellé, puis se replie sur la liste ordonnée des montants « … FCFA » (`Regex.Matches` dans un Assign). Il prend le 2ᵉ montant pour la TVA et le plus grand pour le TTC. Le contrôle de TVA valide ensuite le résultat. Testé sur les 4 documents : **24 champs sur 24** sont corrects, en `eng` comme en `fra`. Le PDF n'a pas de couche texte : `Read PDF Text` renvoie un texte vide, ce qui déclenche `Read PDF With OCR`.

### Ex. 10 – rapprochement Mobile Money (41 transactions)

- **OK** : 36 transactions
- **Écart de montant** : 2 → TX26104 (150 000 contre 150 500) et TX26114 (150 000 contre 147 500)
- **Absente du relevé opérateur** : 2 → TX26108 et TX26121
- **Inconnue du registre interne** : 1 → TX26999 (75 000)

Comme il y a 5 anomalies, l'alerte est envoyée au service Finances.

---

## 4. Déclencheurs (Ex. 7 et 8)

### Ex. 7 – planification (Orchestrator → Process CamDistribBot → Triggers → Time Trigger, fuseau Africa/Douala)

| Trigger | Point d'entrée / argument | Expression cron (Quartz) |
|---|---|---|
| Rapport_Mensuel | `Main.xaml`, in_Mode = `VENTES` | `0 0 7 1 * ?` (le 1er du mois à 07:00) |
| Relances_Hebdo | `Main.xaml`, in_Mode = `RELANCE` | `0 30 8 ? * MON` (chaque lundi à 08:30) |
| Test (à désactiver ensuite) | `Main.xaml` | `0 0/5 * * * ?` (toutes les 5 minutes) |

| Approche | Supervision | Journalisation | Haute disponibilité |
|---|---|---|---|
| Orchestrator Time Trigger | Centralisée (Jobs, alertes, tableau de bord) | Logs centralisés et filtrables | Oui : plusieurs robots / machines, reprise |
| UiPath Assistant (trigger local) | Locale, sur le poste uniquement | Logs locaux du robot | Non : dépend du poste allumé et de la session |
| Planificateur de tâches Windows + `UiRobot.exe execute` | Aucune (code retour seulement) | Fichiers locaux | Non ; à éviter en production |

### Ex. 8.a – événement fichier

Lancer le point d'entrée **`Evenements/SurveillerDepot.xaml`**, puis copier `Exemples_A_Deposer/BC-2026-0451.xlsx` et `BC-2026-0452.xlsx` dans `Data/Input/Depot_Commandes`. Pour chaque bon, le robot écrit `Data/Output/Accuse_<NumCommande>.txt`, envoie un e-mail au commercial et déplace le bon dans `Depot_Commandes/Traites`. Un **Retry Scope** (5 × 2 s) protège la lecture d'un fichier encore verrouillé par la copie.

### Ex. 8.b – événement e-mail

1. Automation Cloud → Integration Service → créer une connexion **Gmail**.
2. Orchestrator → Triggers → **Event Trigger** : connecteur Gmail, événement « Email Received », filtre objet contient `[RAPPORT]`, processus = point d'entrée **`Evenements/RepondreDemandeRapport.xaml`**.
3. Le workflow déclare **`in_UiPathEventObjectId`**. La solution de repli de l'énoncé est implémentée : **Get IMAP Mail Messages** lit les e-mails non lus dont l'objet contient `[RAPPORT]`. Le robot ne répond qu'aux adresses de l'onglet Agences (liste blanche) et joint le dernier rapport.

### Ex. 8.c – comparaison des déclencheurs

| | Planification | Événement fichier local | Event Trigger (Integration Service) | Queue Trigger |
|---|---|---|---|---|
| Latence | Jusqu'à la prochaine échéance | Quasi immédiate | Quelques secondes à 1 min | Quelques secondes |
| Licence robot | Seulement pendant le job | **Occupée en permanence** (le job tourne en boucle) | Seulement pendant le job | Seulement s'il y a des éléments |
| Robustesse | Élevée | Faible : si le job s'arrête, les dépôts sont manqués | Élevée (géré par la plateforme) | Très élevée (reprises, statuts, statistiques) |
| Prérequis | Orchestrator ou Assistant | Robot démarré sur le poste | Automation Cloud + connexion Gmail/Outlook | Orchestrator + file + Dispatcher |

---

## 5. Exercices 11 à 14

- **Ex. 11** : Try Catch BRE / System.Exception dans `Main.xaml`, `SurveillerDepot.xaml` et `RelancerClients.xaml`. Retry Scope sur la connexion web, l'envoi SMTP, la lecture IMAP et la lecture du bon de commande. `GererErreurSysteme.xaml` gère la capture et l'alerte. Le GEH est enregistré dans `project.json` : il journalise toute exception et laisse décider les Try Catch et Retry Scope locaux, sans nouvelle tentative globale (pour ne pas multiplier les essais). Champs de log personnalisés **NumVente** et **Agence** (Add Log Fields dans LireVentes). Lancer **Analyze File → Workflow Analyzer** dans Studio.
- **Ex. 12** : **Dispatcher** = `Relances/DispatcherRelances.xaml` (Add Queue Item, Reference = CodeClient). **Performer** = `Relances/CamDistribBot_Performer.zip`, basé sur le modèle REFramework. `Process.xaml` envoie la relance. Une adresse invalide lève une BusinessRuleException (Failed Business, sans reprise). Une panne SMTP donne Failed Application, avec reprise automatique si elle est activée sur la file. Il faut créer la file `CamDistrib_Relances` (Unique Reference = Yes) et un **Queue Trigger** sur le Performer.
- **Ex. 13** : `Main` avec in_Mode = `CHALLENGE`. Le score est capturé dans `Data/Output/RPAChallenge_Score.png`.
- **Ex. 14 (bonus)** : non réalisé.

### Comparaison des moteurs OCR (Ex. 9.7)

| Moteur | Champs corrects (sur 24) | Remarque |
|---|---|---|
| Tesseract (testé, `eng` et `fra`) | 24 avec repli ; 17 avec les seuls motifs de l’énoncé (TVA trouvée 1 fois sur 4, TTC 0 sur 4) | Sépare les colonnes du bloc des totaux |
| Microsoft OCR | à mesurer sur le poste | Remplacer l'activité Tesseract OCR |
| UiPath Document OCR | à mesurer (clé API Document Understanding gratuite) | Conserve en général mieux la mise en page |

---

## 6. Remarques

- Les sélecteurs des sites tiers (saucedemo, herokuapp, rpachallenge) sont à ré-indiquer avec *Indicate target* si un site modifie sa page.
- Lancer **Analyze File → Workflow Analyzer** avant chaque publication.
