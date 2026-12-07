# Rapport de Travaux Pratiques — CamDistrib-Bot (UiPath)

**Unité d'enseignement :** Automatisation des processus robotiques (RPA)  
**Projet :** `CamDistribBot` — Automatisation des processus mensuels et événementiels de CamDistrib SA  
**Environnement :** UiPath Studio 26.0.194.0 (Windows, VB.NET)  

---

## 1. Contexte et Architecture Générale

CamDistrib SA est un distributeur de produits de grande consommation basé à Ebolowa, opérant sur six agences (**Douala-Akwa, Yaoundé-Mvan, Ebolowa, Bafoussam, Garoua et Kribi**). Le robot **CamDistrib-Bot** automatise :
- La consolidation mensuelle des ventes, la génération des rapports Excel/TXT et l'envoi par e-mail à la Direction Générale ;
- La relance automatique des clients en retard de paiement (mode direct et mode Dispatcher/Performer REFramework) ;
- L'extraction de catalogue concurrent et la gestion d'authentification web ;
- Le traitement événementiel des bons de commande déposés et des demandes `[RAPPORT]` par e-mail ;
- L'extraction OCR des factures fournisseurs scannées et le contrôle de TVA (19,25 %) ;
- Le rapprochement des paiements Mobile Money (MTN MoMo / Orange Money) ;
- La saisie automatisée de formulaires dynamiques (RPA Challenge) et les tests unitaires.

### 1.1 Organisation des Workflows

| Dossier / Fichier | Responsabilité | Exercice |
| :--- | :--- | :--- |
| `Main.xaml` | Orchestrateur principal multi-modes (`in_Mode`) avec `AddLogFields` et `TryCatch` | 1–7, 11 |
| `GlobalHandler.xaml` | Gestionnaire global d'exceptions (`ErrorAction.Retry` x3 puis `Abort`) | 11 |
| `Framework/InitConfig.xaml` | Chargement de `Config/Config.xlsx` (`Settings` + `Constants`) → `Dictionary(Of String, Object)` | 1 |
| `Ventes/LireVentes.xaml` | Lecture, normalisation des agences et filtrage des anomalies | 2 |
| `Ventes/ConsoliderVentes.xaml` | Agrégation par agence, calcul du taux de réalisation et export Excel 3 onglets | 3 |
| `Rapports/GenererRapportTxt.xaml` | Génération du rapport texte à partir de `Modeles/Modele_Rapport.txt` | 4 |
| `Utilitaires/EcrireJournal.xaml` | Journalisation horodatée dans `Data/Output/journal_robot.txt` | 4 |
| `Utilitaires/GererErreurSysteme.xaml` | Capture d'écran (`Data/Output/Erreurs/`) et alerte administrateur | 11 |
| `Mail/EnvoyerRapport.xaml` | Envoi SMTP HTML du rapport avec pièces jointes Excel + TXT | 5.a |
| `Mail/RelancerClients.xaml` | Relance SMTP des clients impayés (`>= SeuilRelance`) et export `Relances_<date>.xlsx` | 5.b |
| `Web/ConnexionBoutique.xaml` | Connexion `saucedemo.com`, extraction catalogue, conversion FCFA, Logout & envoi mail | 6.a |
| `Web/TestLoginEchec.xaml` | Test connexion invalide puis valide sur `the-internet.herokuapp.com/login` (`#flash`) | 6.b |
| `Web/ActualiserTauxUSD.xaml` | Appel API publique de taux de change USD → XAF (`HttpClient`) | 14.d |
| `Web/RPAChallenge.xaml` | Téléchargement Excel et saisie des 10 formulaires dynamiques (`ng-reflect-name`) | 13 |
| `Evenements/TraiterCommande.xaml` | Contrôle impayés client, génération `Accuse_<NumCommande>.txt`, e-mail et archivage | 8.a |
| `Evenements/SurveillerDepotCommandes.xaml` | Surveillance du dossier `Data/Input/Depot_Commandes` | 8.a |
| `Evenements/RepondreRapportEmail.xaml` | Réponse automatique aux e-mails `[RAPPORT]` avec liste blanche `Agences` | 8.b |
| `OCR/ExtraireFactures.xaml` | Extraction OCR (PNG + PDF scanné) et contrôle de cohérence TVA (19,25 %) | 9 |
| `Rapprochement/RapprocherMoMo.xaml` | Full Join `Registre_Interne_MoMo` / `Releve_Operateur_MoMo` + alerte Finances | 10 |
| `Queues/Dispatcher_Relances.xaml` | Alimentation de la file Orchestrator `CamDistrib_Relances` (`AddQueueItem`) | 12 |
| `Queues/Performer_Relances.xaml` | Dépilage REFramework (`GetQueueItem`, `SetTransactionStatus`) | 12 |
| `Tests/Test_LireVentes.xaml` | Test automatisé vérifiant les 107 ventes valides, 2 rejets et normalisation | 14.a |

---

## 2. Partie A — Résultats Chiffrés et Anomalies (Exercices 1 à 6)

### 2.1 Anomalies détectées dans `Ventes_Agences.xlsx` (Exercice 2)

Le fichier `Ventes_Agences.xlsx` (onglet `Ventes_Octobre`) contient **109 lignes** de ventes, dont **3 anomalies volontaires** :

1. **Ligne 12 (`V2026-0011`, Garoua)** : `Quantite = 0` → **Rejetée** (`Quantité <= 0`).
2. **Ligne 27 (`V2026-0026`, Yaoundé-Mvan)** : `PrixUnitaire` vide → **Rejetée** (`Prix unitaire manquant`).
3. **Ligne 42 (`V2026-0041`)** : `Agence = " douala-akwa "` (espaces superflus et minuscules) → **Corrigée** automatiquement en `"Douala-Akwa"` via `.Trim()` et recherche insensible à la casse dans `dtAgences`.

Après nettoyage : **107 ventes valides**, **2 rejets**, et un chiffre d'affaires total de **21 044 300 FCFA** :

| Agence | CA Réalisé (FCFA) | Objectif (FCFA) | Taux de Réalisation | Alerte (< 60 %) |
| :--- | :---: | :---: | :---: | :---: |
| **Douala-Akwa** | 2 552 850 | 6 000 000 | 42,5 % | **OUI** |
| **Yaoundé-Mvan** | 2 811 300 | 5 500 000 | 51,1 % | **OUI** |
| **Ebolowa** | 4 504 650 | 2 500 000 | 180,2 % | NON |
| **Bafoussam** | 5 401 550 | 3 000 000 | 180,1 % | NON |
| **Garoua** | 3 883 150 | 2 800 000 | 138,7 % | NON |
| **Kribi** | 1 890 800 | 2 000 000 | 94,5 % | NON |

### 2.2 Relances Clients (`Clients.xlsx`, Exercice 5.b)

Sur les **15 clients** du fichier, **8 clients** dépassent le seuil de relance (`SeuilRelance = 250 000 FCFA`) : `CL003`, `CL006`, `CL008`, `CL011`, `CL012`, `CL013`, `CL014`, `CL015`. En mode test (`ModeTest = True`), les e-mails sont redirigés vers `MailDestinataireDG`.

---

## 3. Partie B — Planification et Déclenchement Événementiel (Exercices 7 et 8)

### 3.1 Expressions Cron et Déploiement Orchestrator (Exercice 7)

Dans `Main.xaml`, l'argument d'entrée `in_Mode` permet de piloter l'exécution depuis Orchestrator :
- **`Rapport_Mensuel`** : Cron `0 0 7 1 * ?` (le 1er de chaque mois à 07h00, fuseau `Africa/Douala UTC+01:00`), `in_Mode = "COMPLET"`.
- **`Relances_Hebdo`** : Cron `0 30 8 ? * MON` (chaque lundi à 08h30), point d'entrée `Mail/RelancerClients.xaml` ou `Main.xaml` avec `in_Mode = "RELANCE"`.
- **Test rapide** : Cron `0 0/5 * * * ?` (toutes les 5 minutes, désactivé après validation dans *Jobs* et *Logs*).

#### Comparaison des trois approches de planification

| Critère | Orchestrator (Time Trigger) | UiPath Assistant (Local Trigger) | Planificateur de tâches Windows (`UiRobot.exe`) |
| :--- | :--- | :--- | :--- |
| **Supervision** | Centralisée (tableaux de bord, Jobs, alertes) | Locale sur le poste uniquement | Aucune interface RPA (Observateur d'événements) |
| **Journalisation** | Centralisée dans Orchestrator + Elastic/Logs | Logs locaux uniquement | Logs locaux + sortie standard |
| **Haute disponibilité** | Élevée (pool de robots Unattended, basculement) | Faible (dépend d'un poste allumé/connecté) | Faible (point de défaillance unique) |

### 3.2 Déclenchement Événementiel (Exercice 8)

- **8.a Dépôt de bon de commande (`TraiterCommande.xaml`)** :
  - `BC-2026-0451.xlsx` (client `CL004`, impayé 75 000 FCFA < 250 000) → **ACCEPTÉ**.
  - `BC-2026-0452.xlsx` (client `CL003`, impayé 1 250 000 FCFA ≥ 250 000) → **BLOQUÉ**.
  - Un `RetryScope` (3 tentatives, 2 s) protège la lecture Excel contre les verrous de copie en cours, puis le fichier traité est déplacé dans `Depot_Commandes/Traites`.
- **8.b Réception e-mail `[RAPPORT]` (`RepondreRapportEmail.xaml`)** :
  - Vérifie que l'expéditeur figure dans la liste blanche de l'onglet `Agences` de `Ventes_Agences.xlsx` avant de renvoyer le dernier `Rapport_Ventes_*.xlsx` et `.txt`.

### 3.3 Tableau Comparatif des Déclencheurs (Exercice 8.c)

| Critère | Planification (Time Trigger) | Événement fichier local | Event Trigger (Integration Service) | Queue Trigger (Orchestrator) |
| :--- | :--- | :--- | :--- | :--- |
| **Latence** | Élevée (dépend de la fréquence cron) | Quasi instantanée (< 1 s) | Faible (quelques secondes via webhook/polling) | Quasi instantanée (< 5 s) |
| **Conso. licence robot** | Uniquement pendant le créneau | Nécessite un robot/session active à l'écoute | Optimale (déclenchement à la demande) | Optimale (démarre uniquement si file non vide) |
| **Robustesse** | Élevée (reprises gérées par Orchestrator) | Moyenne (dépend du poste local et verrous fichiers) | Élevée (géré dans le cloud, retries) | Très élevée (gestion transactionnelle, SLA, retries) |
| **Prérequis** | Orchestrator + Robot Unattended | UiPath Assistant / Processus long local | Automation Cloud + Connecteur Integration Service | Orchestrator + File d'attente + Dispatcher |

---

## 4. Partie C — OCR, Rapprochement MoMo, Robustesse et REFramework (Exercices 9 à 14)

### 4.1 Extraction OCR des Factures Scannées (Exercice 9)

Le workflow `OCR/ExtraireFactures.xaml` traite les 3 images PNG (`Facture_01_SOCAPALM.png`, `Facture_02_Brasseries.png`, `Facture_03_SODECOTON.png`) et le PDF scanné (`Facture_04_Moulins.pdf` rendu en image via `Windows.Data.Pdf`) avec **Tesseract OCR (`fra`, Scale = 2)** et repli **Microsoft OCR (`fr-FR`)**. Les montants sont extraits par expressions régulières et contrôlés selon :
$$|\text{TVA} - \text{TotalHT} \times 0{,}1925| \le 1 \quad \text{et} \quad |\text{TotalHT} + \text{TVA} - \text{NetTTC}| \le 1$$

#### Comparaison qualitative des moteurs OCR & Approche *Human-in-the-Loop*

| Moteur OCR | Forces | Limites sur documents bruités/inclinés |
| :--- | :--- | :--- |
| **Tesseract OCR** | Open-source, gratuit, bon support français (`fra`) avec `Scale = 2` | Sensible au bruit, aux taches et à l'inclinaison (> 3°) |
| **Microsoft OCR** | Intégré à Windows, rapide, bonne tolérance sur polices standards | Moins paramétrable, confusions ponctuelles sur `0`/`O` ou `1`/`l` |
| **UiPath Document OCR** | Optimisé pour les factures, meilleure gestion de l'inclinaison et des tableaux | Nécessite une clé API / unités AI Document Understanding |

L'approche **Document Understanding** (*Taxonomy Manager* → *Digitize Document* → *Data Extraction Scope* avec *ML Extractor Invoices* → *Present Validation Station / Action Center*) introduit le principe **Human-in-the-Loop** : seules les factures dont le score de confiance est inférieur au seuil ou dont la règle mathématique TVA/TTC échoue (`À VÉRIFIER`) sont routées vers un opérateur humain pour validation avant intégration comptable.

### 4.2 Rapprochement Mobile Money (`Rapprochement/RapprocherMoMo.xaml`, Exercice 10)

Le rapprochement par *Full Join* sur `IdTransaction` entre `Registre_Interne_MoMo.xlsx` (40 lignes) et `Releve_Operateur_MoMo.xlsx` (39 lignes) porte sur **41 transactions uniques** et détecte **5 anomalies** :

| Statut | Nombre | Détail des anomalies |
| :--- | :---: | :--- |
| **OK** | 36 | Transactions conformes entre registre interne et relevé opérateur |
| **Écart de montant** | 2 | `TX26104` (Registre 150 000 vs Relevé 150 500) ; `TX26114` (Registre 150 000 vs Relevé 147 500) |
| **Absente du relevé opérateur** | 2 | `TX26108` (150 000 FCFA, Orange Money) ; `TX26121` (25 000 FCFA, Orange Money) |
| **Inconnue du registre interne** | 1 | `TX26999` (75 000 FCFA, MTN MoMo) |

### 4.3 Robustesse, REFramework, RPA Challenge et Bonus (Exercices 11 à 14)

- **Robustesse (Ex. 11)** : Chaque module dans `Main.xaml` est encapsulé dans un `TryCatch` distinguant `BusinessRuleException` (journalisé en `Warn`, poursuite du traitement) et `System.Exception` (appel à `Utilitaires/GererErreurSysteme.xaml` avec capture d'écran dans `Data/Output/Erreurs/`). Un `GlobalHandler.xaml` est enregistré dans `project.json` (`ErrorAction.Retry` x3). Les appels web et SMTP utilisent `RetryScope`.
- **REFramework & Files d'attente (Ex. 12)** : `Queues/Dispatcher_Relances.xaml` pousse les 8 clients impayés dans `CamDistrib_Relances` avec `Reference = CodeClient` (anti-doublon). `Queues/Performer_Relances.xaml` dépile et met à jour le statut (`Successful` / `Failed` Business ou Application).
- **RPA Challenge (Ex. 13)** : `Web/RPAChallenge.xaml` télécharge `challenge.xlsx`, lance le chrono et remplit les 10 formulaires via les sélecteurs `ng-reflect-name` indépendants de la position, puis capture le score dans `Data/Output/RPAChallenge_Score.png`.
- **Bonus (Ex. 14)** : `Tests/Test_LireVentes.xaml` valide automatiquement les 107 ventes valides, 2 rejets et la normalisation de `V2026-0041` ; `Web/ActualiserTauxUSD.xaml` interroge l'API publique `open.er-api.com` pour actualiser le taux `USD → XAF`.
