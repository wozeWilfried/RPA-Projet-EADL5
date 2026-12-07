# CamDistribBot – Automatisation des activités de CamDistrib
## 1. Présentation du projet
CamDistribBot est un projet d'automatisation robotisée des processus (RPA), développé avec UiPath Studio dans le cadre des travaux pratiques.
Il vise à automatiser plusieurs activités liées à la gestion commerciale, au traitement des factures, au suivi des ventes, au rapprochement des paiements Mobile Money et à la gestion des commandes.
## 2. Technologies utilisées
- UiPath Studio 26.10.0
- UiPath Robot
- Visual Basic .NET
- UiPath Excel Activities
- UiPath PDF Activities
- UiPath OCR Activities
- UiPath Vision 4.5.0
- Fichiers Excel pour les données d'entrée et de sortie
## 3. Architecture du projet
| Dossier | Description |
|---|---|
| Config | Configuration et paramètres du robot |
| Data | Données d'entrée, fichiers de travail et résultats |
| Evenements | Automatisations déclenchées par des événements |
| Factures | Extraction et traitement des factures |
| Framework | Gestion des erreurs et composants communs |
| Mail | Automatisation des échanges par e-mail |
| Modeles | Modèles de rapports et de messages |
| Queues | Dispatcher et Performer |
| Rapports | Génération et rapprochement des rapports |
| Tests | Workflows de tests |
| Ventes | Traitement des données de ventes |
| Web | Automatisations web |
## 4. Fonctionnalités développées
Le projet couvre notamment :
- Le traitement automatisé des factures.
- La surveillance des dépôts de commandes.
- Le traitement des événements liés aux commandes.
- Le rapprochement des transactions Mobile Money.
- Le traitement des ventes et la détection d'anomalies.
- La gestion des files d'attente avec Dispatcher et Performer.
- L'automatisation de formulaires web.
- La gestion des erreurs et la journalisation.
- Les tests de validation des données.
## 5. Données du projet
Les fichiers de données sont organisés dans le dossier `Data/Input`.
Ils comprennent notamment :
- Les fichiers de ventes.
- Les données clients.
- Le registre interne Mobile Money.
- Le relevé de l'opérateur Mobile Money.
- Les factures numérisées.
- Les données destinées aux exercices d'automatisation web.
Les résultats et fichiers temporaires sont exclus du dépôt Git grâce au fichier `.gitignore`.
## 6. Installation et utilisation
1. Installer UiPath Studio.
2. Cloner ou télécharger le dépôt GitHub.
3. Ouvrir le fichier `project.json` dans UiPath Studio.
4. Restaurer les dépendances NuGet du projet.
5. Vérifier les paramètres dans `Config`.
6. Adapter les chemins et les ressources nécessaires à l'environnement d'exécution.
7. Ouvrir le workflow correspondant à l'automatisation souhaitée.
## 7. État d'avancement
Le projet dispose de plusieurs workflows développés et d'une structure organisée.
Certaines fonctionnalités nécessitent encore des validations complémentaires :
- OCR : correction de l'erreur `InvalidInputLanguage` en cours.
- RPA Challenge : validation de l'automatisation web à poursuivre.
- Rapprochement Mobile Money : vérification des résultats à finaliser.
- Tests et gestion des erreurs : validations complémentaires à effectuer.
La publication du projet ne signifie donc pas que tous les exercices sont entièrement validés.
## 8. Version
- Nom : CamDistribBot
- Version du projet : 1.0.2
- Environnement : Windows
- Langage d'expression : Visual Basic
- Framework cible : Windows / .NET 10.0
## 9. Auteur
**Orlys Laeticia MBO'O ATANGANA**
Projet réalisé dans le cadre des travaux pratiques en automatisation robotisée des processus (RPA).
