# CamDistrib-Bot - TP RPA UiPath (C#)

Robot UiPath qui automatise les tâches répétitives d'un distributeur camerounais fictif, **CamDistrib SA** : consolidation des ventes des agences, rapports, e-mails, veille tarifaire web, traitement des bons de commande, OCR des factures fournisseurs et rapprochement Mobile Money.

| | |
| --- | --- |
| **Auteur** | Stéphane DEUTOU |
| **Cours** | RPA - Dr NKONJOH NGOMADE |
| **Outil** | UiPath Studio 2026.0 (Community), projet **Process / Windows / C#** |
| **Point d'entrée** | `Main.xaml`, piloté par l'argument `in_Mode` |

---

## Sommaire

1. [Prérequis](#1-prérequis)
2. [Installation](#2-installation)
3. [Configuration (à faire une fois)](#3-configuration-à-faire-une-fois)
4. [Lancer le robot : un mode par exercice](#4-lancer-le-robot--un-mode-par-exercice)
5. [Résultats attendus, exercice par exercice](#5-résultats-attendus-exercice-par-exercice)
6. [Architecture du projet](#6-architecture-du-projet)
7. [Gestion des erreurs et robustesse](#7-gestion-des-erreurs-et-robustesse)

---

## 1. Prérequis

| Élément | Détail |
| --- | --- |
| Système | Windows 10/11 |
| UiPath Studio | Version 2025.10 ou plus récente (développé sur **2026.0.194 Community**), profil *Studio* |
| UiPath Assistant | Connecté à un Orchestrator (Automation Cloud Community suffit) : nécessaire pour les **Assets** |
| Navigateur | **Mozilla Firefox** avec l'extension **UiPath** activée (Studio → Accueil → Outils → Extensions UiPath → Firefox). Les sélecteurs web ciblent `firefox.exe`. |
| Microsoft Excel | Installé (utilisé pour la mise en forme et le graphique des rapports) |
| Compte e-mail | Un compte Gmail avec validation en 2 étapes et un **mot de passe d'application** (16 caractères) pour l'envoi SMTP |
| Accès Internet | saucedemo.com, the-internet.herokuapp.com, rpachallenge.com, smtp.gmail.com |

Les paquets UiPath sont restaurés automatiquement à l'ouverture du projet :

| Paquet | Version |
| --- | --- |
| UiPath.System.Activities | 26.4.1-preview |
| UiPath.Excel.Activities | 3.6.0-preview |
| UiPath.Mail.Activities | 2.12.10 |
| UiPath.UIAutomation.Activities | 26.10.10 |
| UiPath.PDF.Activities | 4.7.0 |

---

## 2. Installation

1. Ouvrir UiPath Studio → **Ouvrir un projet local** → sélectionner `project.json`.
2. Attendre la fin de la restauration des paquets (barre d'état en bas de Studio).
3. Vérifier que le panneau **Erreurs** est vide après l'ouverture de `Main.xaml`.


---

## 3. Configuration (à faire une fois)

### 3.1 Les deux Assets (identifiants)

Aucun mot de passe n'est écrit en dur dans les workflows. Ils sont lus dans des **Assets de type Credential** du dossier Orchestrator **`Shared`** :

| Nom de l'Asset | Type | Nom d'utilisateur | Mot de passe |
| --- | --- | --- | --- |
| `CamDistrib_SMTP` | Credential | votre adresse Gmail | le **mot de passe d'application** Gmail |
| `CamDistrib_Boutique` | Credential | `standard_user` | `secret_sauce` |

Création : Orchestrator → dossier **Shared** → **Assets** → **Add asset** → type **Credential**.
Dans Studio, vérifier en bas à droite que le projet est rattaché au dossier Orchestrator **Shared**.

### 3.2 Le fichier `Config\Config.xlsx`

Onglet **Settings** : modifier uniquement les adresses e-mail.

| Clé | Rôle | À modifier |
| --- | --- | --- |
| `MailDestinataireDG` | Destinataire du rapport des ventes et du catalogue | Oui |
| `MailCopie` | Copie des rapports | Oui |
| `MailTest` | Reçoit **tous** les e-mails quand `ModeTest = True` | **Oui (votre adresse)** |
| `MailCommercial` | Destinataire des accusés de commande | Oui |
| `ModeTest` | `True` : aucun e-mail ne part vers les vrais destinataires | Laisser `True` |
| `SeuilTauxRealisation` | 0,6 : une agence sous 60 % de son objectif est en alerte | Non |
| `SeuilRelance` | 250 000 FCFA : impayé déclenchant une relance | Non |
| `TauxUSD_FCFA` | 600 : conversion des prix du site concurrent | Non |

> Avec `ModeTest = True`, tous les e-mails du robot (rapports, relances, accusés, alertes) arrivent dans la boîte `MailTest`. C'est le réglage recommandé pour l'évaluation.

### 3.3 Fermer Excel

Avant chaque exécution, fermer les fichiers Excel du projet : un fichier ouvert est verrouillé et provoque une erreur de lecture (gérée par le robot, mais l'étape échoue).

---

## 4. Lancer le robot : un mode par exercice

`Main.xaml` charge la configuration (InitConfig), puis exécute la branche correspondant à **`in_Mode`**.

**Pour choisir le mode** : ouvrir `Main.xaml` → onglet **Arguments** (en bas) → **Valeur par défaut** de `in_Mode` → par exemple `"OCR"` → **Ctrl+S**.

**Pour lancer** : **Ctrl+F5** (Exécuter).
> Préférer Ctrl+F5 à F5 : en mode Débogage, Studio s'arrête sur les exceptions avant que les Try Catch ne les gèrent.

| `in_Mode` | Exercice(s) | Ce que fait le robot | Durée indicative |
| --- | --- | --- | --- |
| `RAPPORT` (ou `TOUT`) | 1, 2, 3, 4, 5.a | Lit et nettoie les ventes, consolide, produit le rapport Excel + TXT, l'envoie par e-mail | ~20 s |
| `RELANCE` | 5.b | Relance par e-mail les clients dont l'impayé ≥ 250 000 FCFA | ~30 s |
| `CATALOGUE` | 6.a | Se connecte à saucedemo.com, extrait le catalogue, convertit en FCFA, se déconnecte, envoie le fichier | ~30 s |
| `COMMANDE` | 8.a (unitaire) | Traite le bon `Exemples_A_Deposer\BC-2026-0451.xlsx` | ~10 s |
| `ECOUTE` | 8.a (événementiel) | Surveille `Data\Input\Depot_Commandes` et traite chaque bon déposé | jusqu'à **Stop** |
| `OCR` | 9 | Extrait par OCR les 4 factures scannées et contrôle leur cohérence | ~30 s |
| `MOMO` | 10 | Rapproche le registre interne et le relevé Mobile Money, alerte les finances | ~15 s |
| `CHALLENGE` | 13 | Réalise le RPA Challenge (rpachallenge.com) | ~1 min 15 |

Exercice **6.b** (connexion à herokuapp) : ouvrir `Web\TesterConnexionHeroku.xaml` → clic droit sur l'onglet → **Exécuter le fichier**.

Exercice **11** (robustesse) : voir la [section 7](#7-gestion-des-erreurs-et-robustesse) pour provoquer volontairement les erreurs.

Chaque exécution ajoute des lignes dans **`Data\Output\journal_robot.txt`** (date | étape | statut).

---

## 5. Résultats attendus, exercice par exercice

Tous les fichiers produits sont dans **`Data\Output\`**.

### Exercice 1 - Configuration (`Framework\InitConfig.xaml`)

Les onglets *Settings* et *Constants* de `Config.xlsx` sont chargés dans un dictionnaire `Config` (clé → valeur), passé à tous les workflows. Journal : `InitConfig | OK`.

### Exercice 2 - Lecture et nettoyage des ventes (`Ventes\LireVentes.xaml`)

Log attendu : **`LireVentes - 107 lignes valides, 2 rejets`**

Les 3 anomalies volontaires du fichier sont traitées :

| Vente | Anomalie | Traitement |
| --- | --- | --- |
| V2026-0011 (Garoua) | Quantité = 0 | **Rejetée** : « Quantité <= 0 » |
| V2026-0026 (Yaoundé-Mvan) | Prix unitaire vide | **Rejetée** : « Prix unitaire vide » |
| V2026-0041 | Agence « ␣douala-akwa␣ » (espaces, minuscules) | **Corrigée** en « Douala-Akwa » et conservée |

### Exercice 3 - Consolidation (`Ventes\ConsoliderVentes.xaml`)

Fichier **`Rapport_Ventes_2026-10.xlsx`**, onglets **Detail**, **Synthese**, **Rejets** (+ graphique du CA par agence). Les agences en alerte sont surlignées.

| Agence | Ventes | CA (FCFA) | Objectif | Taux | Alerte |
| --- | --- | --- | --- | --- | --- |
| Douala-Akwa | 16 | 2 552 850 | 6 000 000 | 42,5 % | **OUI** |
| Yaoundé-Mvan | 17 | 2 811 300 | 5 500 000 | 51,1 % | **OUI** |
| Ebolowa | 25 | 4 504 650 | 2 500 000 | 180,2 % | NON |
| Bafoussam | 22 | 5 401 550 | 3 000 000 | 180,1 % | NON |
| Garoua | 21 | 3 883 150 | 2 800 000 | 138,7 % | NON |
| Kribi | 6 | 1 890 800 | 2 000 000 | 94,5 % | NON |
| **Total** | **107** | **21 044 300** | | | |

La synthèse est calculée avec LINQ (`GroupBy` / `Sum`). Une variante en syntaxe de requête LINQ est conservée, désactivée, dans le workflow à titre d'exemple.

### Exercice 4 - Rapport TXT et journal (`Rapports\GenererRapportTxt.xaml`, `Framework\EcrireJournal.xaml`)

Fichier **`Rapport_Ventes_2026-10.txt`**, généré à partir de `Modeles\Modele_Rapport.txt` : période, nombre de ventes (107), rejets (2), CA total (21 044 300 FCFA), CA par agence aligné en colonnes, liste des agences en alerte.
Fichier **`journal_robot.txt`** : une ligne horodatée par étape.

### Exercice 5 - E-mails (`Mail\EnvoyerMail.xaml`, `EnvoyerRapport.xaml`, `RelancerClients.xaml`)

- **5.a - Mode `RAPPORT`** : e-mail HTML « [CamDistrib] Rapport des ventes 2026-10 » (CA total, nombre de ventes, meilleure agence, agences en alerte), avec le rapport Excel et le TXT en pièces jointes.
- **5.b - Mode `RELANCE`** : un e-mail de relance personnalisé (`Modeles\Modele_Mail_Relance.txt`) par client dont l'impayé ≥ 250 000 FCFA, soit **8 clients** : CL003, CL006, CL008, CL011, CL012, CL013, CL014, CL015. Bilan dans `Relances_<date>.xlsx`.

Tous les envois passent par un workflow unique, **`EnvoyerMail.xaml`** (SMTP Gmail, port 587, StartTLS), qui gère le mode test, les pièces jointes, et un Retry Scope de 3 tentatives.

### Exercice 6 - Applications web

**6.a - Mode `CATALOGUE`** (`Web\ExtraireCatalogue.xaml`), fichier **`Catalogue_Concurrent.xlsx`** :

| Produit | Prix | Prix FCFA |
| --- | --- | --- |
| Sauce Labs Backpack | $29.99 | 17 994 |
| Sauce Labs Bike Light | $9.99 | 5 994 |
| Sauce Labs Bolt T-Shirt | $15.99 | 9 594 |
| Sauce Labs Fleece Jacket | $49.99 | 29 994 |
| Sauce Labs Onesie | $7.99 | 4 794 |
| Test.allTheThings() T-Shirt (Red) | $15.99 | 9 594 |

Étapes : identifiants lus dans l'Asset `CamDistrib_Boutique`, mot de passe saisi en **Secure text** → contrôle de connexion (**Check App State** sur « Products », sinon `BusinessRuleException`) → **Extract Table Data** → conversion → **déconnexion** (menu ☰ → Logout) → e-mail avec le fichier.

**6.b - `Web\TesterConnexionHeroku.xaml`** : deux tentatives de connexion (mauvais puis bon mot de passe). Journal attendu :

```text
… | Your password is invalid!       | ConnexionHeroku
… | You logged into a secure area!  | ConnexionHeroku
```

### Exercice 8.a - Déclenchement par dépôt de fichier

**Test unitaire (mode `COMMANDE`)** : traite `Exemples_A_Deposer\BC-2026-0451.xlsx`.

**Test événementiel (mode `ECOUTE`)** :

1. Lancer Main en mode `ECOUTE` : le panneau Sortie affiche « en attente de bons de commande… ».
2. **Copier** `Exemples_A_Deposer\BC-2026-0451.xlsx` dans `Data\Input\Depot_Commandes\`, puis faire de même avec `BC-2026-0452.xlsx`.
3. Cliquer sur **Stop** dans Studio une fois les deux bons traités.

| Bon | Client | Impayé | Statut attendu |
| --- | --- | --- | --- |
| BC-2026-0451 | CL004 – Alimentation Générale TAGNE | 75 000 | **ACCEPTÉ** |
| BC-2026-0452 | CL003 – Boutique MAMAN NGONO | 1 250 000 | **BLOQUÉ** (motif : impayé de 1 250 000 FCFA) |

Résultats : `Accuse_BC-2026-0451.txt` et `Accuse_BC-2026-0452.txt`, un e-mail par commande, et les bons déplacés dans `Depot_Commandes\Traites\`.

Mécanisme : **Trigger Scope** + **File Change Trigger** (`*.xlsx`, événement *Created*, sous-dossiers exclus, fichiers temporaires `~$` ignorés, traitement séquentiel). Le **Retry Scope** autour de la lecture gère un fichier encore en cours de copie.

### Exercice 9 - OCR des factures (`OCR\ExtraireFactures.xaml`)

Fichier **`Factures_Extraites.xlsx`**, onglets **Factures** et **Texte_OCR** (texte brut lu par l'OCR). Log : `4 factures traitées, 4 OK`.

| Facture | Fournisseur | N° | Date | HT | TVA 19,25 % | TTC | Statut |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01 (PNG) | SOCAPALM Distribution | FAC-2026-1037 | 22/10/2026 | 2 607 850 | 502 011 | 3 109 861 | OK |
| 02 (PNG) | Brasseries & Boissons du Sud | FAC-2026-1074 | 26/10/2026 | 551 200 | 106 106 | 657 306 | OK |
| 03 (PNG) | SODECOTON Négoce | FAC-2026-1111 | 18/10/2026 | 1 098 800 | 211 519 | 1 310 319 | OK (HT recalculé) |
| 04 (PDF scanné) | Moulins du Littoral SA | FAC-2026-1148 | 04/10/2026 | 617 700 | 118 907 | 736 607 | OK |

- PNG : **Load Image** + **Tesseract OCR**.
- PDF : **Read PDF Text**. Il renvoie un texte vide car le PDF est une image scannée ; le robot bascule alors sur **Read PDF With OCR**.
- Extraction par **expressions régulières** ; **contrôle de cohérence** : TVA = 19,25 % du HT et HT + TVA = TTC, à 1 FCFA près.
- Facture 03 : l'OCR lit « co 098.800 » au lieu de « 1 098 800 ». Le contrôle détecte l'incohérence, et le HT est reconstitué par TTC − TVA, avec un statut explicite pour la traçabilité.

### Exercice 10 - Rapprochement Mobile Money (`Rapprochement\RapprocherMoMo.xaml`)

Fichier **`Rapprochement_MoMo.xlsx`**, onglets **Tout** (41 transactions, anomalies colorées), **Anomalies** et **Synthese**. Log : `41 transactions, 5 anomalies`.

| Transaction | Registre interne | Relevé opérateur | Statut |
| --- | --- | --- | --- |
| TX26104 | 150 000 | 150 500 | Écart de montant |
| TX26108 | 150 000 | - | Absente du relevé opérateur |
| TX26114 | 150 000 | 147 500 | Écart de montant |
| TX26121 | 25 000 | - | Absente du relevé opérateur |
| TX26999 | - | 75 000 | Inconnue du registre interne |

Synthèse : OK 36, Absente du relevé 2, Écart de montant 2, Inconnue du registre 1.
E-mail « [ALERTE MoMo] 5 anomalie(s) de rapprochement » avec un tableau HTML et le fichier joint.

La jointure est une **jointure complète (Full Outer Join)**, réalisée en LINQ. Une jointure interne ferait disparaître les 3 transactions présentes d'un seul côté.

### Exercice 11 - Robustesse

Voir la [section 7](#7-gestion-des-erreurs-et-robustesse).

### Exercice 13 - RPA Challenge (`Web\RPAChallenge.xaml`)

Résultat obtenu : **« Your success rate is 100% (70 out of 70 fields) »**, capture dans `RPAChallenge_Score.png`.

Les champs du formulaire changent de position à chaque soumission, et leurs attributs `id` et `name` sont aléatoires. Chaque **Type Into** utilise donc un **sélecteur strict** sur l'attribut stable `ng-reflect-name`, sans ancre ni sélecteur approximatif :

```text
<webctrl tag='INPUT' ng-reflect-name='labelFirstName' />
```

Avant l'exécution : supprimer les anciens `challenge*.xlsx` du dossier **Téléchargements**. Le robot lit le plus récent.

---

## 6. Architecture du projet

```text
CamDistribBot/
├── Main.xaml                       Point d'entrée : InitConfig puis Switch sur in_Mode (un Try Catch par mode)
├── GlobalHandler.xaml              Global Exception Handler (2 réessais puis arrêt)
├── Framework/
│   ├── InitConfig.xaml             Config.xlsx → Dictionary<string, object>
│   ├── EcrireJournal.xaml          Une ligne horodatée dans journal_robot.txt
│   └── GererErreur.xaml            Capture d'écran + e-mail administrateur en cas d'erreur technique
├── Ventes/
│   ├── LireVentes.xaml             Lecture, validation et normalisation des ventes (ex. 2)
│   └── ConsoliderVentes.xaml       Synthèse par agence + rapport Excel (ex. 3)
├── Rapports/
│   └── GenererRapportTxt.xaml      Rapport TXT à partir d'un modèle (ex. 4)
├── Mail/
│   ├── EnvoyerMail.xaml            Envoi SMTP générique (mode test, pièces jointes, Retry Scope)
│   ├── EnvoyerRapport.xaml         E-mail HTML du rapport (ex. 5.a)
│   └── RelancerClients.xaml        Relances des impayés (ex. 5.b)
├── Web/
│   ├── ExtraireCatalogue.xaml      saucedemo.com (ex. 6.a)
│   ├── TesterConnexionHeroku.xaml  herokuapp, échec puis réussite (ex. 6.b)
│   └── RPAChallenge.xaml           rpachallenge.com (ex. 13)
├── Evenements/
│   ├── TraiterCommande.xaml        Traitement d'un bon de commande (ex. 8.a)
│   └── SurveillerDepot.xaml        Écoute du dossier de dépôt (Trigger Scope)
├── OCR/
│   └── ExtraireFactures.xaml       OCR + regex + contrôle de cohérence (ex. 9)
├── Rapprochement/
│   └── RapprocherMoMo.xaml         Rapprochement Mobile Money (ex. 10)
├── Config/Config.xlsx              Paramètres (aucun mot de passe)
├── Data/Input/                     Données d'entrée
├── Data/Output/                    Résultats (rapports, journal, captures d'erreur)
├── Modeles/                        Modèles de rapport TXT et d'e-mails
├── Exemples_A_Deposer/             Bons de commande de test
└── _sauvegarde/                    Anciennes versions des workflows (historique des corrections)
```

**Principes appliqués :**
- Un workflow = une responsabilité. Les données circulent par arguments `in_` / `out_`.
- Aucun chemin absolu, aucun identifiant en dur : configuration dans `Config.xlsx`, secrets dans des Assets.
- Un seul point d'envoi d'e-mail (`EnvoyerMail.xaml`) et un seul point de journalisation (`EcrireJournal.xaml`).

---

## 7. Gestion des erreurs et robustesse

| Mécanisme | Où | Comportement |
| --- | --- | --- |
| **Try Catch** par mode | `Main.xaml` | `BusinessRuleException` → Log Warn + journal « ALERTE MÉTIER ». Autre exception → Log Error + `GererErreur` + journal « ERREUR ». Le robot ne plante pas. |
| **GererErreur** | `Framework\GererErreur.xaml` | Capture d'écran dans `Data\Output\Erreurs\Erreur_<étape>_<date>.png` + e-mail à l'administrateur (étape, date, machine, message, capture jointe) |
| **Retry Scope** | Connexion saucedemo, envoi SMTP, lecture d'un bon en cours de copie, lecture du fichier du RPA Challenge | Réessais automatiques des erreurs passagères |
| **Global Exception Handler** | `GlobalHandler.xaml` | Pour les erreurs non gérées : Log Error, 2 réessais (*Retry*), puis arrêt propre (*Abort*) |
| **BusinessRuleException** | `ExtraireCatalogue.xaml` | Levée si la connexion à la boutique échoue (règle métier, pas une panne technique) |
| **Journal** | `journal_robot.txt` | Trace de chaque étape : OK, ALERTE MÉTIER ou ERREUR |

**Démonstrations :**

1. **Erreur gérée par le Try Catch** : ouvrir `Data\Input\Ventes_Agences.xlsx` dans Excel, puis lancer le mode `RAPPORT` (Ctrl+F5).
   → Journal : `LireVentes | ERREUR : The process cannot access the file…` ; capture d'écran dans `Data\Output\Erreurs\` ; e-mail « [ERREUR CamDistrib-Bot] LireVentes ». Le robot se termine normalement.
2. **Erreur gérée par le Global Exception Handler** : ouvrir `Config\Config.xlsx` dans Excel, puis lancer n'importe quel mode. InitConfig est hors des Try Catch.
   → Panneau Sortie : 3 lignes « GLOBAL HANDLER … (tentative 1/2/3) », puis arrêt propre.

Fermer les fichiers Excel après les démonstrations.

---

