# TP4  -  CamDistrib-Bot (UiPath)

Projet : `Solution/tp4`  -  ensemble de robots UiPath pour CamDistrib SA (Ebolowa).

> **Fiche source** : `TP_Global_Complet.zip` → `TP 4/TP_RPA_UiPath_CamDistribBot.docx`
> (Dr NKONJOH NGOMADE Armel). Les données fournies ont été copiées à la racine du projet
> (`Config/`, `Data/`, `Modeles/`, `Exemples_A_Deposer/`).

## 1. Architecture livrée

```
tp4/
├── Main.xaml                              ← orchestration (Partie A)
├── Framework/InitConfig.xaml              ← Ex. 1 : Config.xlsx → Dictionary
├── Ventes/LireVentes.xaml                 ← Ex. 2 : lecture + nettoyage (107 valides / 2 rejets)
├── Ventes/ConsoliderVentes.xaml           ← Ex. 3 : 3 onglets + agrégats par agence
├── Rapports/GenererRapportTxt.xaml        ← Ex. 4 : rapport TXT + journal
├── Rapports/FusionnerPDF.xaml             ← Ex. 14 : fusion de plusieurs PDF
├── OCR/ExtraireFactures.xaml              ← Ex. 9 : extraction et contrôles OCR
├── Rapprochement/RapprocherMoMo.xaml      ← Ex. 10 : jointure des paiements MoMo
├── Evenements/TraiterCommande.xaml        ← Ex. 8a : bon de commande déposé
├── Web/ExtraireCatalogue.xaml             ← Ex. 6 : saucedemo.com (cibles à indiquer)
├── Config/Config.xlsx                     ← Settings / Constants / Assets
├── Data/Input/…                           ← données fournies
├── Data/Output/…                          ← rapports générés
├── Modeles/…                              ← modèles TXT / HTML
├── Exemples_A_Deposer/…                   ← 2 bons de commande de test
├── README.md / RAPPORT.md
└── project.json                           ← Portable, expressions C#
```

Conventions : un workflow = une responsabilité ; arguments `in_`, `out_` ; variables PascalCase ;
chaque workflow démarre par un `Log Message` Info.

## 2. Ce qui fonctionne et a été exécuté

```bash
cd Solution/tp4
export HELM_LOCAL_DIR="$HOME/Library/Caches/UiPath/Helm/1.205.0-darwin-arm64"
uip rpa run --file-path Main.xaml --project-dir . --output json
```

Résultat réel (verdict `hasErrors: false`) :

```
CamDistrib-Bot  -  démarrage
InitConfig  -  lecture de Config.xlsx
UrlBoutique = https://www.saucedemo.com
LireVentes  -  lecture de Data\Input\Ventes_Agences.xlsx
LireVentes  -  107 valides, 2 rejets
ConsoliderVentes  -  mois 2026-11
ConsoliderVentes  -  CA total 21044300 FCFA, 2 alerte(s)
GenererRapportTxt  -  mois 2026-11
RapprocherMoMo  -  rapprochement des paiements
RapprocherMoMo  -  5 anomalie(s)
CamDistrib-Bot  -  terminé.
```

Fichiers produits dans `Data/Output/` :
- `Rapport_Ventes_2026-11.xlsx`  -  onglets `Detail`, `Synthese`, `Rejets`
- `Rapport_Ventes_2026-11.txt`  -  rapport texte (modèle + balises remplacées)
- `journal_robot.txt`  -  journal horodaté
- `Rapprochement_MoMo.xlsx`  -  onglets `Tout`, `Anomalies`, `Synthese`
- `Accuse_BC-2026-0451.txt`, `Accuse_BC-2026-0452.txt` (tests Ex. 8a)

État de validation : les workflows locaux, y compris OCR et fusion PDF, sont chargés par le
compilateur UiPath. Document OCR doit être exécuté sur un Robot Windows avec la clé configurée.
Le workflow Web conserve des cibles UIA à indiquer dans Studio, car elles doivent être capturées
sur la page réelle.

Relances de vérification du 04/12/2026 : `Main.xaml` a terminé sans erreur avec `in_EnvoyerMails=true`. Les workflows e-mail ont tourné en `ModeTest=True` et ont généré un rapport simulé ainsi que huit relances sous `Data/Output/Emails_Simules/`. Aucun SMTP n'a été contacté pendant ce run. `TraiterCommande.xaml`
sur une copie de `BC-2026-0452.xlsx` a produit un accusé et le statut `BLOQUÉ` ;
`FusionnerPDF.xaml` a fusionné deux copies du PDF de démonstration en un PDF de 2 pages.
`Web/ExtraireCatalogue.xaml` a été lancé et s'est arrêté avant interaction avec 4 diagnostics
de cibles UIA manquantes. Les tests PDF et commande ont utilisé des fichiers temporaires.

## 3. Exercices  -  état d'avancement

| Ex. | Sujet | État |
|---|---|---|
| 1 | Charger la configuration | ✅ `Framework/InitConfig.xaml`, exécuté |
| 2 | Lire et nettoyer les ventes | ✅ `Ventes/LireVentes.xaml`, exécuté (107/2) |
| 3 | Consolider + rapport Excel | ✅ `Ventes/ConsoliderVentes.xaml`, exécuté (3 onglets) |
| 4 | Rapport TXT + journal | ✅ `Rapports/GenererRapportTxt.xaml`, exécuté |
| 5a | E-mail rapport à la DG | ✅ Exécuté en simulation depuis `Main.xaml` ; rapport simulé généré, SMTP non sollicité |
| 5b | Relance des clients | ✅ Exécuté en simulation ; 8 relances générées et journalisées, SMTP non sollicité |
| 6 | Web saucedemo.com | ⚠️ `Web/ExtraireCatalogue.xaml` créé, cibles à indiquer dans Studio |
| 6b | Test échec de connexion (the-internet) | 📋 Procédure dans §4 |
| 7 | Déclenchement par planification | 📋 Procédure Orchestrator dans §5 |
| 8a | Dépôt d'un bon de commande | ✅ `Evenements/TraiterCommande.xaml`, testé (ACCEPTÉ / BLOQUÉ) |
| 8b | Déclencheur e-mail `[RAPPORT]` | 📋 Procédure Integration Service dans §5 |
| 8c | Tableau comparatif des déclencheurs | ✅ Dans `RAPPORT.md` |
| 9 | OCR des factures | ✅ `OCR/ExtraireFactures.xaml` + moteur Vision natif macOS ; 4/4 factures extraites (`Factures_Extraites.xlsx`) |
| 10 | Rapprochement Mobile Money | ✅ `Rapprochement/RapprocherMoMo.xaml`, exécuté (5 anomalies) |
| 11 | Robustesse / exceptions | ⚠️ `Main.xaml` journalise le type et le message, puis propage l'erreur ; retry et alertes restent à ajouter |
| 12 | REFramework + files d'attente | 📋 Procédure dans §6 |
| 13 | RPA Challenge (10 formulaires) | ✅ Réalisé dans le projet `tp3` |
| 14 | Bonus | ✅ `Rapports/FusionnerPDF.xaml` exécuté avec 2 PDF (sortie de 2 pages) ; autres pistes §6 |

## 4. Compléter les exercices restants dans Studio

### Envoi réel (solution livrée)

Le runtime UiPath ne peut pas joindre `smtp.gmail.com` ici. Les deux workflows mail appellent donc
`Tools/send_mail.py` via `Invoke Code` (SMTP Gmail + mot de passe d'application lu depuis l'asset
`CamDistrib_SMTP`, puis supprimé du JSON temporaire). **Chaque exécution envoie réellement** le
rapport (avec PJ) et les relances à `wilfriedwoze@gmail.com`.

### 5.a Envoyer le rapport à la Direction

`Mail/EnvoyerRapport.xaml` est livré : `Get Robot Credential` (asset `CamDistrib_SMTP`),
modèle HTML `Modele_Mail_Rapport.html` avec balises remplacées, `Send SMTP Mail Message`
(StartTLS, `IsBodyHtml=True`, pièces jointes = rapport Excel + TXT).
`ModeTest=True` dans Config écrit un fichier de simulation par e-mail sous `Data/Output/Emails_Simules/`.

Les deux workflows mail sont appelés depuis `Main.xaml` **uniquement si**
`in_EnvoyerMails = True` (argument d'entrée, `False` par défaut). Avec `ModeTest=True`, ils
écrivent les courriels simulés dans `Data/Output/Emails_Simules/` sans contacter le serveur SMTP.
Cette exécution a été vérifiée le 04/12/2026. Pour relancer la simulation :

```bash
uip rpa run --file-path Main.xaml --project-dir . \
  --input-arguments '{"in_EnvoyerMails":true}'
```

Il faut au préalable créer l'asset Credential `CamDistrib_SMTP` dans Orchestrator.

Ancienne procédure de référence (si vous recréez le workflow) :

1. `Get Robot Credential` avec `AssetName = in_Config("CredentialSMTP").ToString` → `secPwd`,
   `Username = in_Config("MailDestinataireDG")`.
2. `Read Text File` sur `Modeles/Modele_Mail_Rapport.html`, puis remplacez `{Mois}`, `{CATotal}`,
   `{NbVentes}`, `{MeilleureAgence}`, `{AgencesAlerte}`, `{DateGeneration}`.
3. `Send SMTP Mail Message` :
   - `Server = in_Config("SMTPServeur")`, `Port = 587`, `Secure Connection = StartTLS`,
   - `IsBodyHtml = True`, `Body = htmlRemplace`,
   - `Attachments = {cheminRapportExcel, cheminRapportTxt}`.
4. Gardez `ModeTest = True` pour vérifier les fichiers simulés sans envoyer d'e-mail.

> Ne mettez jamais de mot de passe en clair dans le workflow (asset Credential uniquement).

### 5.b Relancer les clients en retard

`Mail/RelancerClients.xaml` est livré : filtre LINQ `MontantImpaye >= SeuilRelance`, modèle
`Modele_Mail_Relance.txt`, envoi personnalisé, suivi dans `Data/Output/Relances_<date>.xlsx`
avec les colonnes Code, RaisonSociale, Montant, DateEnvoi, Statut.

Ancienne procédure de référence (si vous recréez le workflow) :

1. `Read Range` sur `Data/Input/Clients.xlsx` (onglet `Clients`) → `dtClients`.
2. `Filter Data Table` : `MontantImpaye >= Convert.ToDouble(in_Config("SeuilRelance"))`.
3. `Read Text File` sur `Modeles/Modele_Mail_Relance.txt`.
4. `For Each Row` : remplacez `{CodeClient}`, `{RaisonSociale}`, `{MontantImpaye}`,
   `{DateEcheance}`, puis `Send SMTP Mail Message`.
5. Construisez `dtRelances` (Code, RaisonSociale, Montant, DateEnvoi, Statut) et
   `Write Range` dans `Data/Output/Relances_<date>.xlsx`.

### 6. Connexion au catalogue web

`Web/ExtraireCatalogue.xaml` contient la séquence de navigation, de connexion, de collecte,
de conversion USD vers FCFA et d'écriture Excel. Les cibles UIA ne sont pas encore enregistrées :
la séquence n'est donc pas exécutable en l'état. Pour la terminer :

1. Indiquer les 5 cibles `TODO Indicate` (Username, Password, Login, Check App State « Products »,
   Table Extraction, Logout) dans Studio, avec l'extension UiPath installée.
2. Remplacer la variable temporaire `motDePasseBoutique` par un `Get Robot Credential`
   (asset `CamDistrib_Boutique`, `standard_user` / `secret_sauce`) et passer le mot de passe
   en **Secure Text** de `Type Into`.
3. **6.b** : sur `https://the-internet.herokuapp.com/login`, tester successivement un mauvais
   mot de passe puis `tomsmith` / `SuperSecretPassword!` ; récupérer `#flash` avec `Get Text`
   et distinguer « connexion réussie » / « identifiants invalides » (levée d'une
   `BusinessRuleException` sur échec d'authentification).

### 9. OCR des factures — solution macOS livrée ✅

`OCR/ExtraireFactures.xaml` est livré et **exécuté avec succès** : les 4 factures sont extraites
dans `Data/Output/Factures_Extraites.xlsx` (onglets `Factures` et `TexteOCR`), toutes avec le
statut `OK`.

Solution retenue (pas de package OCR tiers, pas de clé API) :
- `Tools/ocr_vision.swift` compilé en `Tools/ocr_vision` : framework **Vision** natif de macOS
  (Swift/Foundation/ImageIO), langue `fr-FR`, niveau `accurate`.
- Le workflow lance cet exécutable via `Invoke Code` (helper hors-UI), récupère le texte dans
  `texteOCR`, puis applique les regex du TP et le contrôle de cohérence
  (`|TVA − HT×0,1925| ≤ 1` et `|HT + TVA − TTC| ≤ 1`).
- Pour les PDF scannés : `sips -s format png` convertit le PDF en image dans `Data/Temp/`, puis le
  même moteur Vision est appliqué (`Read PDF Text` renvoyait une chaîne vide sur ces scans).

Résultats : `FAC-2026-1037` (2 607 850 FCFA), `FAC-2026-1074` (551 200),
`FAC-2026-1111` (1 098 800), `FAC-2026-1148` (617 700) — tous cohérents.

#### Ancienne procédure de référence (moteur OCR tiers)

`OCR/ExtraireFactures.xaml` contient la boucle sur les images PNG et PDF, l'extraction par
expressions régulières, les contrôles de cohérence et l'écriture de `Factures_Extraites.xlsx`
(onglets `Factures` et `TexteOCR`). La colonne `DateFacture` est incluse dans le résultat.

Le projet racine est actuellement `Portable`, tandis que `UiPath.OCR.Activities.UiPathDocumentOCR`
est Windows uniquement. Exécutez cet exercice sur un Robot Windows. Dans Project Settings →
UiPath.OCR.Activities → UiPathDocumentOCR, renseignez `ApiKey` avec la clé Document Understanding.
La clé reste hors du XAML et du dépôt.

Le workflow utilise `Read PDF Text` pour les PDF. Le repli `Read PDF With OCR` reste à configurer
dans le projet Windows après migration, puis à valider dans Studio avec les PDF scannés fournis.
En attendant, un PDF sans texte exploitable doit ressortir avec le statut `À VÉRIFIER`.

Expressions d'extraction utilisées :

```text
N°\s*Facture\s*:\s*(FAC-\d{4}-\d{4})
Date\s*:\s*(\d{2}/\d{2}/\d{4})
Total\s*HT\s*:?\s*([\d\s\.]+)\s*F
TVA[^:]*:\s*([\d\s\.]+)\s*F
Net.{0,15}TTC\s*:?\s*([\d\s\.]+)\s*F
```

Contrôle de cohérence : `|TVA - TotalHT × 0,1925| <= 1` et
`|TotalHT + TVA - NetTTC| <= 1`, sinon statut `À VÉRIFIER`.
Le résultat écrit une ligne par facture et conserve le texte OCR brut dans un second onglet.

## 5. Déclenchement (Partie B)

### 7. Planification (Time Trigger)

1. `uip rpa pack` puis publication vers Orchestrator (`uip rpa publish`), ou **Publish** depuis Studio.
2. Orchestrator → **Automations → Processes** → ajouter `CamDistribBot` (point d'entrée `Main.xaml`).
3. Onglet **Triggers → Add a new trigger → Time Trigger** :
   - `Rapport_Mensuel`  -  fuseau `Africa/Douala (UTC+01:00)`, cron `0 0 7 1 * ?` (le 1er à 07 h 00).
   - `Relances_Hebdo`  -  cron `0 30 8 ? * MON` (chaque lundi à 08 h 30).
   - Test : `0 0/5 * * * ?` (toutes les 5 min), puis désactiver.
4. Sans Orchestrator : Assistant → **Triggers → Add → Time trigger**.

### 8.a Événement fichier

Le workflow `Evenements/TraiterCommande.xaml` est prêt et testé. Pour le déclenchement :
`Trigger Scope` (mode Sequential, boucle infinie) + `File Change Trigger`
(`Path = DossierDepot`, `Filter = *.xlsx`, `ChangeType = Created`), then
`args.FileChangeInfo.FullPath` → `Invoke Workflow File`. Ajoutez un `Retry Scope` (3 essais, 5 s)
pour le cas où le fichier est encore verrouillé pendant la copie.

Test réalisé :
- `BC-2026-0451` (CL004, impayé 75 000 FCFA) → **ACCEPTÉ**
- `BC-2026-0452` (CL003, impayé 1 250 000 FCFA) → **BLOQUÉ**

### 8.b Événement e-mail

1. Automation Cloud → **Integration Service** → connexion Gmail / Outlook 365.
2. Orchestrator → **Triggers → Event Trigger** : connecteur Gmail, événement `Email Received`,
   filtre objet contenant `[RAPPORT]`.
3. Dans le processus : argument `in_UiPathEventObjectId` + `Get Email by Id` (ou `Get IMAP Mail Messages`).
4. Réponse avec le dernier rapport en pièce jointe, **uniquement** aux expéditeurs de l'onglet `Agences` (liste blanche).

## 6. Robustesse, REFramework et bonus

- **Ex. 11** : `Main.xaml` entoure le processus d'un `Try Catch`, journalise le type et le message
  dans les logs UiPath, puis relance l'exception pour que le job reste en échec. Pour compléter
  l'exercice, distinguer `BusinessRuleException` (journaliser et continuer) des pannes techniques,
  ajouter un `Retry Scope` limité, une capture d'écran d'erreur et une alerte administrateur.
- **Ex. 12** : Dispatcher (lit `Clients.xlsx` → `Add Queue Item` dans `CamDistrib_Relances`,
  `Reference = CodeClient` pour éviter les doublons) + Performer REFramework
  (`Get Transaction Item` → relance → `Set Transaction Status`). Déclenchement par `Queue Trigger`.
- **Ex. 14** : `Rapports/FusionnerPDF.xaml` fusionne les PDF d'un dossier, vérifie qu'il y en a
  au moins deux et retourne le chemin de sortie. Il reste à ajouter des tests automatisés
  (`Verify Expression`), un formulaire attended (`Create Form`) et l'API de taux de change
  (`HTTP Request` + désérialisation JSON).

## 7. Écarts d'environnement (macOS)

- La fiche demande un **projet Windows VB.NET** ; macOS ne prend en charge que les projets
  **cross-platform**. Le projet est donc **Portable / C#**, comme `tp1`, `tp2` et `tp3`.
- Le bloc *Use Excel File* (`ExcelApplicationCard`, Windows-only) est remplacé par les activités
  classiques `Read Range` / `Write Range` avec `WorkbookPath` + `SheetName`.
- Les chemins `Data\Input\...` de `Config.xlsx` sont normalisés (`\` → `/`) dans les workflows.
- Les cibles web et l'OCR nécessitent l'extension navigateur et les permissions macOS
  d'accessibilité / enregistrement d'écran  -  non disponibles lors de la construction.
