# TP4  -  CamDistrib-Bot : compte rendu d'exécution

Projet : `Solution/tp4`  -  Portable / C# (macOS). Fiche source : `TP_Global_Complet.zip`.

## 1. Exécution réelle

```bash
cd /Users/wilfried/Documents/UiPath/Solution/tp4
export HELM_LOCAL_DIR="$HOME/Library/Caches/UiPath/Helm/1.205.0-darwin-arm64"
uip rpa run --file-path Main.xaml --project-dir . --output json
```

**Verdict : `hasErrors: false`, `errorMessage: null`**, durée ~1 s.

| Étape | Résultat observé |
|---|---|
| `InitConfig` | 21 clés chargées depuis `Config.xlsx` (Settings + Constants). `UrlBoutique = https://www.saucedemo.com`. |
| `LireVentes` | **109 lignes lues → 107 valides, 2 rejets**. `V2026-0041` (`' douala-akwa '`) corrigée en `Douala-Akwa`. |
| `ConsoliderVentes` | **CA total = 21 044 300 FCFA**, **2 agences en alerte** (Douala-Akwa 42,5 %, Yaoundé-Mvan 51,1 %, seuil 60 %). |
| `GenererRapportTxt` | Rapport TXT généré depuis `Modele_Rapport.txt`, toutes balises remplacées ; journal horodaté. |
| `RapprocherMoMo` | **5 anomalies** détectées sur la jointure Full. |

### Anomalies volontaires des ventes (Ex. 2)

| NumVente | Problème | Décision |
|---|---|---|
| `V2026-0011` | `Quantite = 0` | **Rejetée**  -  motif « Quantité ≤ 0 » |
| `V2026-0026` | `PrixUnitaire` vide | **Rejetée**  -  motif « Prix unitaire vide » |
| `V2026-0041` | Agence `' douala-akwa '` (espaces + casse) | **Corrigée** → `Douala-Akwa` (recherche insensible à la casse dans `dtAgences`) |

### Anomalies Mobile Money (Ex. 10)

| IdTransaction | Montant | Statut |
|---|---|---|
| `TX26104` | 150 000 | Écart de montant (relevé : 150 500) |
| `TX26108` | 150 000 | Absente du relevé opérateur |
| `TX26114` | 150 000 | Écart de montant |
| `TX26121` | 25 000 | Absente du relevé opérateur |
| `TX26999` | 75 000 | Inconnue du registre interne |

### Test du trigger fichier (Ex. 8a)

```
BC-2026-0451 (CL004, impayé 75 000 FCFA < 250 000) → ACCEPTÉ
BC-2026-0452 (CL003, impayé 1 250 000 FCFA ≥ 250 000) → BLOQUÉ
```

Accusés écrits dans `Data/Output/Accuse_<NumCommande>.txt` ; bons déplacés dans
`Data/Input/Depot_Commandes/Traites/`.

## 2. Fichiers produits

| Fichier | Onglets / contenu |
|---|---|
| `Data/Output/Rapport_Ventes_2026-11.xlsx` | `Detail` (107 lignes + Montant), `Synthese` (6 agences), `Rejets` (2 lignes + MotifRejet) |
| `Data/Output/Rapport_Ventes_2026-11.txt` | Rapport texte formaté, montants en `N0 fr-FR` |
| `Data/Output/journal_robot.txt` | Exécution du 04/12/2026 : 107 ventes, 2 rejets, 2 alertes |
| `Data/Output/Rapprochement_MoMo.xlsx` | `Tout`, `Anomalies` (5), `Synthese` (nb par statut) |
| `Data/Output/Accuse_BC-2026-045{1,2}.txt` | Accusés de réception |

## 3. Synthèse par agence (calculée)

| Agence | Ventes | CA (FCFA) | Objectif | Taux | Alerte |
|---|---:|---:|---:|---:|:---:|
| Douala-Akwa | 16 | 2 552 850 | 6 000 000 | 42,5 % | OUI |
| Yaoundé-Mvan | 17 | 2 811 300 | 5 500 000 | 51,1 % | OUI |
| Ebolowa | 25 | 4 504 650 | 2 500 000 | 180,2 % | NON |
| Bafoussam | 22 | 5 401 550 | 3 000 000 | 180,1 % | NON |
| Garoua | 21 | 3 883 150 | 2 800 000 | 138,7 % | NON |
| Kribi | 6 | 1 890 800 | 2 000 000 | 94,5 % | NON |

## 4. Tableau comparatif des déclencheurs (Ex. 8c)

| Mécanisme | Latence | Licence robot | Robustesse | Prérequis |
|---|---|---|---|---|
| **Time Trigger** (Orchestrator) | Planifiée, précise à la seconde | Unattended (consomme un slot au lancement) | Élevée : supervision, logs, retries, HA | Orchestrator + licence + processus publié |
| **Assistant  -  déclencheur local temporel** | Planifiée, dépend du poste | Attended / Developer | Moyenne : s'arrête si le poste est éteint ou l'Assistant fermé | Assistant connecté |
| **File Change Trigger** (Trigger Scope local) | Quelques secondes après création | Attended / Developer | Moyenne : boucle infinie à maintenir, verrouillage de fichier à gérer (Retry Scope) | Studio/Assistant, dossier surveillé |
| **Event Trigger  -  Integration Service** | Quelques secondes (push) | Unattended | Élevée : theoretically push, filtres serveur, mais dépend du connecteur | Connexion Gmail/Outlook, Orchestrator |
| **Queue Trigger** | Immédiate dès l'ajout d'un item | Unattended (Performer) | Très élevée : transactions, statuts, reprises automatiques | File Orchestrator + Dispatcher/Performer |

## 5. Points techniques notables

- **Normalisation des agences** : `dtAgences.AsEnumerable().Where(... Equals(..., StringComparison.OrdinalIgnoreCase))` puis `DefaultIfEmpty(...).First()`.
- **Montant** : colonne calculée `Quantite × PrixUnitaire` ajoutée par `Add Data Column` (Double).
- **Agrégats** : LINQ `Count`/`Sum` sur `in_dtVentes.AsEnumerable()` par agence ; `TauxRealisation = CA / Objectif`.
- **Format monétaire** : `ToString("N0", new CultureInfo("fr-FR"))` → `21 044 300 FCFA` (espace insécable francophone).
- **Jointure MoMo** : Full join reproduite par deux `For Each Row` (registre puis relevé) avec recherche par `IdTransaction`.
- **Publication** : `uip rpa pack` / `uip rpa publish` (non exécuté ici  -  évite d'envoyer une version sur le tenant partagé).

> **Note sur la période** : la fiche prescrit `Now.AddMonths(-1)` pour nommer le rapport.
> L'exécution du 04/12/2026 produit donc `Rapport_Ventes_2026-11.*` alors que le classeur source
> s'appelle `Ventes_Octobre`. Ce décalage est attendu (la date de la machine a avancé depuis la
> première exécution du 27/11/2026) ; les deux séries de rapports sont conservées dans `Data/Output/`.

## 5bis. Envoi des e-mails

Les workflows utilisent `Tools/send_mail.py` (SMTP Gmail via `Invoke Code`) : les mails partent
vraiment à chaque exécution, avec le credential de l'asset `CamDistrib_SMTP`.

### Historique (04/12/2026)

Les destinataires de `Config.xlsx` ont été remplacés par **wilfriedwoze@gmail.com**. L'asset
Credential `CamDistrib_SMTP` a été créé dans Orchestrator (dossier `Shared`) avec le mot de
passe d'application fourni.

Le runtime UiPath n'ayant pas pu ouvrir de connexion SMTP vers `smtp.gmail.com`, les deux e-mails
ont été **envoyés réellement depuis le terminal** avec le même contenu que celui généré par les
workflows (`Data/Output/Emails_Simules/`) :
- `[RAPPORT] Ventes CamDistrib  -  2026-11` avec les 2 pièces jointes (XLSX + TXT) ;
- `CamDistrib  -  relances clients` avec les 8 relances (`CL003`, `CL006`, `CL008`, `CL011`,
  `CL012`, `CL013`, `CL014`, `CL015`).

`ModeTest` est remis à `True` : le projet reste lançable sans dépendre du SMTP. Les workflows
mail utilisent l'asset Credential en mode réel (aucun mot de passe en clair dans le XAML).

Au run UiPath du 04/12/2026, `Main.xaml` a aussi été lancé avec `in_EnvoyerMails=true`. Les deux
workflows ont terminé en mode simulation et ont créé `Rapport_2026-11.txt` ainsi que huit fichiers
de relance sous `Data/Output/Emails_Simules/`. `ModeTest=True` signifie qu'aucune connexion SMTP
n'a été tentée durant ce run. Les messages réellement envoyés depuis le terminal ci-dessus sont
un envoi antérieur distinct.

## 6. Limites et état des exercices non exécutés

Vérification du 04/12/2026 : `Main.xaml` a terminé sans erreur avec `in_EnvoyerMails=true`,
a régénéré les rapports de novembre 2026 et les huit relances en mode simulation. `TraiterCommande.xaml`, lancé sur une copie temporaire de
`BC-2026-0452.xlsx`, a produit l'accusé attendu et `BLOQUÉ` (impayé de 1 250 000 FCFA).
`FusionnerPDF.xaml` a fusionné deux copies temporaires du PDF de démonstration ; le résultat
est un PDF valide de 2 pages. Le lancement de `Web/ExtraireCatalogue.xaml` s'arrête avant
interaction sur les 4 diagnostics de cibles UIA manquantes.

| Exercice | Limite |
|---|---|
| 5a/5b (e-mail) | Les deux workflows ont été exécutés avec `Main.xaml` et `in_EnvoyerMails=true` en `ModeTest=True` : rapport simulé et huit relances produits sous `Data/Output/Emails_Simules/`. Ce run n'a pas contacté SMTP ; l'envoi via UiPath exige l'asset Credential `CamDistrib_SMTP` et `ModeTest=False`. |
| 6 (web) | L'utilisateur confirme que Sauce Demo s'ouvre dans Chrome avec le VPN. La capture UIA locale reste bloquée : `uip rpa uia snapshot capture` ne produit aucun instantané et la validation du workflow ne répond pas. Les cibles sont toujours à indiquer dans Studio; l'exercice n'a pas encore été exécuté avec succès. |
| 9 (OCR) | ✅ Résolu : moteur **Vision natif macOS** (`Tools/ocr_vision`, Swift) appelé via `Invoke Code`, avec conversion PDF→PNG par `sips`. Les 4 factures sont extraites et cohérentes (`Factures_Extraites.xlsx`). |
| 7, 8b, 12 | nécessitent Orchestrator/Integration Service ; procédures pas-à-pas dans `README.md` §5-6. |
| 11 | `Main.xaml` journalise l'exception et la propage ; retry, capture d'écran et alerte admin restent à intégrer. |
| 14 | `Rapports/FusionnerPDF.xaml` livré ; les tests automatisés, le formulaire attended et l'API de taux restent des pistes. |

La compilation XAML n'a plus de diagnostic sur les workflows OCR et fusion PDF. Le build complet
reste bloqué par les cibles non indiquées de `Web/ExtraireCatalogue.xaml` et par l'absence du CLI
dotnet pour le packaging/signature. Le projet `tp4` est ouvert dans UiPath Studio. Le 04/12/2026, l'utilisateur a confirmé que Sauce Demo s'ouvre dans Chrome après activation du VPN. Les commandes UiPath `uia snapshot capture` et `rpa validate` sont toutefois restées bloquées sans produire de résultat; les cibles du workflow web restent donc à indiquer dans Studio, et son exécution complète n'est pas encore vérifiée. Les erreurs UIA apparaissent deux fois car la copie source
est incluse dans le dossier racine et dans la solution importée.

> Environnement : projet **Portable / C#** (macOS ne prend pas en charge les projets Windows/VB.NET),
> activités Excel classiques à la place de *Use Excel File*, chemins Windows normalisés `\` → `/`.
