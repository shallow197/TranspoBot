# TranspoBot — Rapport de projet

**Application web de gestion de transport urbain avec assistant conversationnel (Text-to-SQL)**

---

## Page de garde

| | |
|---|---|
| **Établissement** | École Supérieure Polytechnique (ESP) — Université Cheikh Anta Diop de Dakar (UCAD) |
| **Filière** | Génie Logiciel et Systèmes d’Information (GLSi) |
| **Niveau** | Licence 3 |
| **Unité d’enseignement** | Projet / Application web et bases de données |
| **Titre du projet** | **TranspoBot** — Plateforme de pilotage d’une compagnie de transport avec interrogation en langage naturel |
| **Encadrant pédagogique** | Pr. Ahmath Bamba MBACKÉ |
| **Année universitaire** | 2025 — 2026 |
| **Date de rendu** | *(à compléter)* |

**Étudiants du groupe** *(à compléter)*

| Nom et prénom | Matricule | Signature |
|---------------|-----------|-----------|
| | | |
| | | |

---

## Table des matières

1. Introduction et contexte  
2. Dictionnaire de données  
3. Modèle Conceptuel de Données (MCD)  
4. Modèle Logique de Données (MLD) et Modèle Physique (MPD)  
5. Architecture technique  
6. Description des fonctionnalités développées  
7. Prompt engineering et justification sécurité  
8. Exemples de dialogues avec le modèle de langage  
9. Guide d’installation et de déploiement  
10. Tests réalisés et résultats  
11. Difficultés rencontrées et solutions  
12. Conclusion et perspectives  
13. Annexes (prompt système, schéma SQL)  
14. Bibliographie et webographie  

---

## 1. Introduction et contexte

### 1.1. Problématique

Les opérateurs de transport collectif (lignes urbaines, interurbaines, navettes) doivent quotidiennement consolider des informations sur la flotte, les chauffeurs, les trajets effectués, les recettes et les incidents. Ces données sont souvent stockées dans des bases relationnelles, alors que les décideurs et gestionnaires n’ont pas toujours une maîtrise approfondie du langage SQL. La traduction d’une question métier (« Quelle est la recette totale du mois de mars ? », « Quels véhicules sont en maintenance ? ») en requête SQL peut constituer un frein à l’exploitation des données.

### 1.2. Objectifs du projet

Le projet **TranspoBot** propose une application web dont les objectifs sont les suivants :

- **Centraliser** la gestion opérationnelle de la compagnie (véhicules, chauffeurs, lignes, tarifs, trajets, incidents) dans une base MySQL structurée.  
- **Offrir une interface de consultation** (tableau de bord, listes) accessible depuis un navigateur, sans installation logicielle côté client.  
- **Permettre l’interrogation en langage naturel** grâce à un assistant conversationnel : le système envoie la question à un modèle de langage (LLM) configuré pour produire une requête **SELECT** uniquement, puis exécute cette requête et affiche les résultats.  
- **Sécuriser la chaîne Text-to-SQL** (contraintes sur le prompt, filtrage côté serveur, paramétrage des écritures en base) afin de limiter les risques d’altération ou de destruction des données.

### 1.3. Périmètre et positionnement

Le périmètre fonctionnel couvre :  
- la **lecture** des données via l’API REST et le chat (sélections SQL) ;  
- la **création** de véhicules et de chauffeurs via des points d’entrée dédiés (requêtes paramétrées) ;  
- la **visualisation** de statistiques agrégées et de listes détaillées (véhicules, chauffeurs, incidents, lignes avec tarifs).

Le projet s’inscrit dans le cadre de la **Licence 3 GLSi** à l’ESP/UCAD : il met en œuvre la modélisation de données (MCD/MLD), la programmation web (FastAPI, HTML/CSS/JavaScript), l’accès à une base SGBDR (MySQL), ainsi que l’intégration d’un service d’intelligence artificielle générative (API OpenAI, modèle **gpt-4o-mini**).

### 1.4. Choix technologiques (synthèse)

| Couche | Technologie |
|--------|-------------|
| Backend | Python 3, **FastAPI** (ASGI), **Uvicorn** |
| Persistance | **MySQL** 8.x (utf8mb4), connecteur `mysql-connector-python` |
| Intelligence artificielle | API **OpenAI** (chat completions), modèle **gpt-4o-mini** ; `temperature=0` pour la réduction de l’aléatoire |
| Frontend | **HTML5**, **CSS3**, **JavaScript** (vanilla), sans framework |
| Validation & sérialisation | **Pydantic** v2 |
| Déploiement (exemple) | **Railway** (Procfile, `railway.json`, Dockerfile optionnel), variables d’environnement |

### 1.5. Cadre académique et méthodologie

Ce rapport s’inscrit dans l’enseignement de **Génie Logiciel et Systèmes d’Information** à l’ESP/UCAD : il met en œuvre la modélisation Merise (MCD, MLD), le passage au schéma physique MySQL, l’architecture logicielle en couches, ainsi qu’une **critique** des choix techniques (sécurité, performance, maintenabilité). La démarche adoptée suit un cycle itératif : **analyse du domaine** (transport), **conception** des données et des interfaces, **implémentation** (backend, frontend, intégration LLM), puis **tests** et validation.

### 1.6. État de l’art succinct (Text-to-SQL et assistants)

Les systèmes **Text-to-SQL** combinent des modèles de langage et des bases relationnelles pour traduire une question en langage naturel en requête SQL. Les travaux récents montrent que les grands modèles de langage atteignent des scores élevés sur des benchmarks ; toutefois, en contexte **production**, il demeure nécessaire d’imposer des **contraintes** (lecture seule, schéma connu, limitation des résultats) et de **valider** les requêtes sur le serveur. TranspoBot illustre cette approche pragmatique : le LLM n’est pas un substitut à la base de données, mais un **générateur de requêtes** supervisé par des règles applicatives.

---

## 2. Dictionnaire de données

Le schéma physique est défini dans le script `schema.sql`. L’encodage retenu est **utf8mb4** avec **utf8mb4_unicode_ci**, pour le support des caractères étendus et des emojis éventuels dans l’interface.

### 2.1. Table `vehicules`

Représente une unité de la flotte (bus, minibus, taxi).

| Attribut | Type | Contraintes | Description |
|----------|------|-------------|-------------|
| `id` | INT | PK, AUTO_INCREMENT | Identifiant unique du véhicule |
| `immatriculation` | VARCHAR(20) | NOT NULL, UNIQUE | Identifiant légal du véhicule |
| `type` | ENUM | 'bus', 'minibus', 'taxi' | Catégorie |
| `capacite` | INT | NOT NULL | Nombre de places passagers |
| `statut` | ENUM | 'actif', 'maintenance', 'hors_service' | Disponibilité opérationnelle |
| `kilometrage` | INT | défaut 0 | Kilométrage courant |
| `date_acquisition` | DATE | NULL autorisé | Date d’entrée dans la flotte |
| `created_at` | TIMESTAMP | défaut CURRENT_TIMESTAMP | Horodatage de création de la ligne |

### 2.2. Table `chauffeurs`

Représente un conducteur de la compagnie.

| Attribut | Type | Contraintes | Description |
|----------|------|-------------|-------------|
| `id` | INT | PK, AUTO_INCREMENT | Identifiant unique |
| `nom` | VARCHAR(100) | NOT NULL | Nom de famille |
| `prenom` | VARCHAR(100) | NOT NULL | Prénom |
| `telephone` | VARCHAR(20) | NULL | Coordonnées |
| `numero_permis` | VARCHAR(30) | NOT NULL, UNIQUE | Identifiant du permis de conduire |
| `categorie_permis` | VARCHAR(5) | NULL | Catégorie (ex. D, B) |
| `disponibilite` | BOOLEAN | défaut TRUE | Disponibilité pour affectation |
| `vehicule_id` | INT | NULL, FK → `vehicules(id)` | Véhicule habituellement affecté (optionnel) |
| `date_embauche` | DATE | NULL | Date d’embauche |
| `created_at` | TIMESTAMP | défaut CURRENT_TIMESTAMP | Horodatage de création |

### 2.3. Table `lignes`

Décrit une ligne commerciale (itinéraire type) entre une origine et une destination.

| Attribut | Type | Contraintes | Description |
|----------|------|-------------|-------------|
| `id` | INT | PK, AUTO_INCREMENT | Identifiant unique |
| `code` | VARCHAR(10) | NOT NULL, UNIQUE | Code court (ex. L1, L2) |
| `nom` | VARCHAR(100) | NULL | Libellé descriptif |
| `origine` | VARCHAR(100) | NOT NULL | Point de départ |
| `destination` | VARCHAR(100) | NOT NULL | Point d’arrivée |
| `distance_km` | DECIMAL(6,2) | NULL | Distance indicative |
| `duree_minutes` | INT | NULL | Durée indicative du trajet |

### 2.4. Table `tarifs`

Tarification par ligne et par type de client.

| Attribut | Type | Contraintes | Description |
|----------|------|-------------|-------------|
| `id` | INT | PK, AUTO_INCREMENT | Identifiant unique |
| `ligne_id` | INT | NOT NULL, FK → `lignes(id)` | Ligne concernée |
| `type_client` | ENUM | 'normal', 'etudiant', 'senior' | Catégorie tarifaire |
| `prix` | DECIMAL(10,2) | NOT NULL | Montant (ex. en FCFA) |

### 2.5. Table `trajets`

Représente un trajet **réellement effectué** (instance opérationnelle) : une ligne donnée, un chauffeur, un véhicule, des horaires et un indicateur financier.

| Attribut | Type | Contraintes | Description |
|----------|------|-------------|-------------|
| `id` | INT | PK, AUTO_INCREMENT | Identifiant unique |
| `ligne_id` | INT | NOT NULL, FK → `lignes(id)` | Ligne concernée |
| `chauffeur_id` | INT | NOT NULL, FK → `chauffeurs(id)` | Chauffeur |
| `vehicule_id` | INT | NOT NULL, FK → `vehicules(id)` | Véhicule utilisé |
| `date_heure_depart` | DATETIME | NOT NULL | Départ |
| `date_heure_arrivee` | DATETIME | NULL | Arrivée (NULL si en cours) |
| `statut` | ENUM | 'planifie', 'en_cours', 'termine', 'annule' | Cycle de vie |
| `nb_passagers` | INT | défaut 0 | Charge transportée |
| `recette` | DECIMAL(10,2) | défaut 0 | Recette associée au trajet |
| `created_at` | TIMESTAMP | défaut CURRENT_TIMESTAMP | Horodatage de création |

### 2.6. Table `incidents`

Événement anormal lié à un trajet effectué.

| Attribut | Type | Contraintes | Description |
|----------|------|-------------|-------------|
| `id` | INT | PK, AUTO_INCREMENT | Identifiant unique |
| `trajet_id` | INT | NOT NULL, FK → `trajets(id)` | Trajet concerné |
| `type` | ENUM | 'panne', 'accident', 'retard', 'autre' | Nature de l’incident |
| `description` | TEXT | NULL | Détail libre |
| `gravite` | ENUM | 'faible', 'moyen', 'grave' | Gravité |
| `date_incident` | DATETIME | NOT NULL | Date et heure de l’incident |
| `resolu` | BOOLEAN | défaut FALSE | Indique si le dossier est clos |
| `created_at` | TIMESTAMP | défaut CURRENT_TIMESTAMP | Horodatage de création |

---

## 3. Modèle Conceptuel de Données (MCD)

Le MCD exprime les **entités** du domaine « transport urbain », leurs **attributs** principaux et les **associations** avec cardinalités. Il est décrit ici en langage naturel (représentation textuelle équivalente à un diagramme Merise).

### 3.1. Entités

- **VEHICULE** : unité de la flotte (immatriculation, type, capacité, statut, kilométrage, date d’acquisition).  
- **CHAUFFEUR** : personne habilitée à conduire (nom, prénom, téléphone, permis, disponibilité, date d’embauche).  
- **LIGNE** : itinéraire commercial (code, nom, origine, destination, distance, durée).  
- **TARIF** : grille tarifaire (type de client, prix) pour une ligne donnée.  
- **TRAJET** : occurrence d’un service sur une ligne donnée, à une date donnée, avec chauffeur et véhicule.  
- **INCIDENT** : événement lié à un trajet (type, description, gravité, date, résolution).

### 3.2. Associations et cardinalités

- **Affecter (CHAUFFEUR → VEHICULE)** : un chauffeur peut être affecté à **zéro ou un** véhicule « principal » ; un véhicule peut être associé à **zéro ou un** chauffeur dans cette modélisation simplifiée (référence optionnelle `vehicule_id` côté chauffeur). Cette relation est **optionnelle** côté chauffeur pour permettre les affectations temporaires ou les chauffeurs sans véhicule fixe.

- **Composer (LIGNE → TARIF)** : une ligne possède **un à plusieurs** tarifs (un par type de client ou combinaison métier) ; chaque tarif concerne **exactement une** ligne. Cardinalité : **LIGNE (1,n) — TARIF (1,1)**.

- **Réaliser (TRAJET)** : un trajet est **réalisé sur** une ligne (**1,1**), par **un** chauffeur (**1,1**), avec **un** véhicule (**1,1**). Réciproquement, une ligne, un chauffeur ou un véhicule peuvent intervenir dans **plusieurs** trajets au fil du temps.

- **Signaler (TRAJET → INCIDENT)** : un trajet peut donner lieu à **zéro ou plusieurs** incidents ; un incident est rattaché à **exactement un** trajet. Cardinalité : **TRAJET (0,n) — INCIDENT (1,1)**.

### 3.3. Cohérence métier

Le MCD distingue clairement la **ligne** (référentiel commercial) du **trajet** (exécution réelle). Les **tarifs** dépendent de la ligne ; les **recettes** et **passagers** sont portés au niveau du **trajet**, ce qui reflète la comptabilité opérationnelle.

### 3.4. Règles de gestion (invariants)

- Un **trajet** doit référencer une ligne, un chauffeur et un véhicule **existants** (intégrité référentielle).  
- Un **incident** est toujours rattaché à un **trajet** déjà enregistré ; on ne modélise pas d’incident « hors trajet » dans cette version.  
- Les **tarifs** sont multi-valués par ligne (plusieurs types de client) ; l’absence de tarif pour une ligne donnée se traduit par une liste vide côté API après jointure externe.  
- La **recette** est stockée au niveau du trajet ; elle peut différer du calcul théorique « tarif × passagers » selon les remises ou les règles locales non modélisées.

---

## 4. Modèle Logique de Données (MLD)

Le MLD relaie le MCD vers le schéma relationnel MySQL : chaque entité forte devient une table ; les associations sont traduites en **clés étrangères** avec les règles d’intégrité référentielle.

### 4.1. Clés primaires

| Table | Clé primaire |
|-------|----------------|
| `vehicules` | `id` |
| `chauffeurs` | `id` |
| `lignes` | `id` |
| `tarifs` | `id` |
| `trajets` | `id` |
| `incidents` | `id` |

### 4.2. Clés étrangères

| Table | Attribut | Référence |
|-------|----------|-----------|
| `chauffeurs` | `vehicule_id` | `vehicules(id)` |
| `tarifs` | `ligne_id` | `lignes(id)` |
| `trajets` | `ligne_id` | `lignes(id)` |
| `trajets` | `chauffeur_id` | `chauffeurs(id)` |
| `trajets` | `vehicule_id` | `vehicules(id)` |
| `incidents` | `trajet_id` | `trajets(id)` |

### 4.3. Contraintes d’unicité

- `vehicules.immatriculation` : UNIQUE.  
- `chauffeurs.numero_permis` : UNIQUE.  
- `lignes.code` : UNIQUE.

### 4.4. Normalisation

Le schéma est en **troisième forme normale (3FN)** pour les entités principales : les attributs non clés dépendent directement de la clé primaire, et les dépendances transitives évidentes sont évitées (les tarifs sont isolés dans `tarifs`, les recettes par trajet dans `trajets`).

### 4.5. Modèle Physique de Données (MPD) — implémentation MySQL

Le passage au MPD consiste en la création effective des tables via `CREATE TABLE`, le choix des types (`INT`, `VARCHAR`, `DECIMAL`, `ENUM`, `DATETIME`, `BOOLEAN`, `TEXT`, `TIMESTAMP`) et l’activation des **clés étrangères** au sein du moteur InnoDB. Les `ENUM` assurent un **domaine de valeurs** contraint côté SGBD (types de véhicules, statuts de trajet, gravité d’incident). Les index implicites sur les clés primaires et les index UNIQUE (`immatriculation`, `numero_permis`, `code` ligne) favorisent les jointures et les recherches fréquentes. Le script `schema.sql` inclut en outre un **jeu de données** représentatif (véhicules, chauffeurs, lignes, tarifs, trajets, incidents) permettant de valider l’application sans saisie manuelle prolongée.

---

## 5. Architecture technique

### 5.1. Vue d’ensemble

L’application suit une architecture **client-serveur** en trois blocs :

1. **Client** : navigateur web (HTML/CSS/JS) ; consommation des API REST en JSON (`fetch`).  
2. **Serveur applicatif** : FastAPI (Python) ; routage HTTP, validation Pydantic, exécution SQL, appel HTTP sortant vers le LLM.  
3. **Base de données** : MySQL ; persistance relationnelle.

Le schéma logique suivant résume les flux :

```
┌─────────────────┐     HTTPS/HTTP      ┌──────────────────────────┐
│  Navigateur     │ ◄──────────────────► │  FastAPI (Uvicorn)       │
│  (HTML/JS)      │  JSON /api/*        │  app.py                  │
└─────────────────┘                     │  • Routes REST           │
        │                               │  • execute_query / insert│
        │                               │  • ask_llm()             │
        │                               └───────────┬──────────────┘
        │                                           │
        │                                           │ mysql-connector
        │                                           ▼
        │                               ┌──────────────────────────┐
        │                               │  MySQL (transpobot)      │
        │                               └──────────────────────────┘
        │                                           ▲
        │                               │ HTTPS      │
        │                               │ OpenAI API │
        │                               └────────────┘
        │                                           │
        └───────────────────────────────────────────┘
                    (optionnel : même origine si
                     statique servi par FastAPI)
```

### 5.2. Rôle des composants

- **FastAPI** : expose les endpoints (`/api/chat`, `/api/stats`, `/api/vehicules`, etc.), documente automatiquement l’API (`/docs`), gère les erreurs HTTP (403, 503, 400).  
- **Uvicorn** : serveur ASGI pour le déploiement en production.  
- **MySQL** : stockage transactionnel ; les jointures SQL pour les vues « incidents » ou « trajets récents » sont exécutées côté serveur.  
- **StaticFiles** : le dossier `static/` peut être monté à la racine pour servir `index.html` (déploiement unifié).  
- **OpenAI** : génération de **SELECT** à partir du prompt système et de la question utilisateur.

### 5.3. Variables d’environnement

| Variable | Rôle |
|----------|------|
| `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` | Connexion MySQL |
| `OPENAI_API_KEY` | Authentification API OpenAI |
| `LLM_MODEL` | Modèle (ex. `gpt-4o-mini`) |
| `LLM_BASE_URL` | Point d’accès (par défaut `https://api.openai.com/v1`) |

### 5.4. Séquence type « question utilisateur » (logique)

1. Le navigateur envoie `POST /api/chat` avec `{ "question": "..." }`.  
2. FastAPI valide le corps JSON (modèle Pydantic `ChatMessage`).  
3. La fonction `ask_llm` envoie à l’API OpenAI les messages **système** (prompt + schéma) et **utilisateur** (question).  
4. La réponse textuelle est **parsée** pour extraire un objet JSON contenant `sql` et `explication`.  
5. Si `sql` est défini, `execute_query` vérifie l’absence de mots-clés interdits, ouvre une connexion MySQL, exécute la requête et retourne les lignes sous forme de dictionnaires.  
6. La réponse HTTP agrège l’explication, le SQL, les données et le nombre de lignes.

Ce scénario met en évidence la **séparation** entre génération (LLM) et exécution (MySQL), point central de l’architecture.

---

## 6. Description des fonctionnalités développées

### 6.1. Interface web (frontend)

- **Tableau de bord** : indicateurs agrégés (nombre de trajets terminés, trajets en cours, véhicules actifs, incidents non résolus, **recette totale** formatée en FCFA).  
- **Onglets** : listes **Véhicules** (badges de statut colorés), **Chauffeurs**, **Incidents** ; chargement différé à la première ouverture.  
- **Trajets récents** : synthèse des derniers trajets avec statut.  
- **Assistant conversationnel** : saisie de questions, suggestions de requêtes, affichage de la réponse, du SQL et d’un tableau de résultats.  
- **Expérience utilisateur** : indicateur de chargement (spinner), mise en page responsive (grilles adaptatives, défilement horizontal des tableaux sur mobile).

### 6.2. API REST (backend)

| Méthode | Chemin | Description |
|---------|--------|-------------|
| `POST` | `/api/chat` | Question en langage naturel → réponse LLM + exécution SQL + données |
| `GET` | `/api/stats` | Statistiques agrégées pour le tableau de bord |
| `GET` | `/api/vehicules` | Liste des véhicules |
| `GET` | `/api/chauffeurs` | Chauffeurs avec immatriculation du véhicule joint |
| `GET` | `/api/trajets/recent` | Trajets récents avec ligne et chauffeur |
| `GET` | `/api/incidents` | Incidents avec trajet, chauffeur et ligne |
| `GET` | `/api/lignes` | Lignes avec tarifs agrégés par ligne |
| `POST` | `/api/vehicules` | Création d’un véhicule (corps JSON validé par Pydantic) |
| `POST` | `/api/chauffeurs` | Création d’un chauffeur |
| `GET` | `/health` | Health check pour le déploiement |

### 6.3. Chaîne Text-to-SQL

1. L’utilisateur envoie une question.  
2. Le backend appelle le LLM avec le **prompt système** (schéma + règles).  
3. La réponse est parsée en JSON (`sql`, `explication`).  
4. Si `sql` est non nul, `execute_query` applique un **filtrage** (lecture seule) puis exécute la requête.  
5. La réponse JSON regroupe explication, SQL, données et nombre de lignes.

---

## 7. Prompt engineering et justification sécurité

### 7.1. Contenu du prompt système (extrait logique)

Le prompt système intégré dans `app.py` assigne au modèle le rôle d’assistant **TranspoBot**, injecte une description synthétique des tables (`DB_SCHEMA`) et impose des règles :

1. **Générer uniquement des requêtes SELECT** (pas d’INSERT, UPDATE, DELETE, DROP).  
2. **Répondre en JSON** avec les clés `sql` et `explication` ; si la question ne peut pas être traduite, retourner `sql: null` avec une explication.  
3. **Utiliser des alias** clairs et **LIMIT 100** pour borner les résultats.

### 7.2. Paramètres du modèle

- **`temperature = 0`** : réduit la variabilité des sorties, favorise des requêtes plus stables et reproductibles.  
- **Timeout HTTP** (ex. 30 s) : limite le blocage en cas de latence réseau.

### 7.3. Justification sécurité (défense en profondeur)

La sécurité ne repose pas uniquement sur le **prompt** (qui peut être contourné ou mal interprété). Le backend implémente des **contrôles complémentaires** :

1. **Filtrage syntaxique** (`execute_query`) : rejet (HTTP 403) si la chaîne SQL contient les mots-clés `INSERT`, `UPDATE`, `DELETE`, `DROP` (expression régulière insensible à la casse). Ainsi, même une réponse LLM malveillante ou erronée ne peut pas exécuter ces opérations via le chemin « chat ».  
2. **Écritures séparées** : les créations de véhicules et chauffeurs passent par des **requêtes paramétrées** (`%s`) et des modèles Pydantic, ce qui limite l’injection SQL par concaténation de chaînes.  
3. **Gestion des erreurs MySQL** : messages d’erreur explicites côté API (503 en cas de connexion ou d’exécution SQL en lecture), évitant les plantages silencieux.

### 7.4. Limites

- Les requêtes **SELECT** mal formulées peuvent encore être coûteuses (jointures lourdes) : le **LIMIT** dans le prompt et les index sur les clés étrangères limitent partiellement le risque.  
- Une **fuite de données** par requête SELECT trop large reste possible : des politiques de rôles MySQL ou un schéma en lecture restreinte pourraient être ajoutés en prolongement.

---

## 8. Exemples de dialogues avec le modèle de langage

Les cinq exemples suivants illustrent le **comportement attendu** du modèle (questions métier, SQL généré et interprétation). Les requêtes SQL sont **indicatives** et alignées sur le schéma `transpobot` ; en production, la formulation exacte peut varier légèrement tout en restant sémantiquement équivalente.

### Exemple 1 — Agrégation simple

| Élément | Contenu |
|---------|---------|
| **Utilisateur** | « Combien de trajets ont été marqués comme terminés ? » |
| **SQL généré** | `SELECT COUNT(*) AS nb_trajets_termines FROM trajets WHERE statut = 'termine' LIMIT 100;` |
| **Interprétation** | Comptage des enregistrements `trajets` dont le statut opérationnel est « terminé ». |

### Exemple 2 — Filtrage sur la flotte

| Élément | Contenu |
|---------|---------|
| **Utilisateur** | « Quels véhicules sont actuellement en maintenance ? » |
| **SQL généré** | `SELECT id, immatriculation, type, capacite, kilometrage FROM vehicules WHERE statut = 'maintenance' ORDER BY immatriculation LIMIT 100;` |
| **Interprétation** | Sélection des véhicules dont le statut est « maintenance », avec informations d’identification. |

### Exemple 3 — Jointure et agrégation financière

| Élément | Contenu |
|---------|---------|
| **Utilisateur** | « Quelle est la recette totale des trajets terminés ? » |
| **SQL généré** | `SELECT COALESCE(SUM(recette), 0) AS recette_totale FROM trajets WHERE statut = 'termine' LIMIT 100;` |
| **Interprétation** | Somme des recettes pour les trajets complétés ; `COALESCE` gère l’absence de lignes. |

### Exemple 4 — Incidents non résolus

| Élément | Contenu |
|---------|---------|
| **Utilisateur** | « Liste les incidents graves qui ne sont pas encore résolus. » |
| **SQL généré** | `SELECT i.id, i.type, i.description, i.date_incident, t.id AS trajet_id FROM incidents i JOIN trajets t ON i.trajet_id = t.id WHERE i.gravite = 'grave' AND i.resolu = FALSE ORDER BY i.date_incident DESC LIMIT 100;` |
| **Interprétation** | Filtrage sur la gravité et le flag de résolution ; jointure avec `trajets` pour contextualiser l’incident. |

### Exemple 5 — Question hors périmètre SQL

| Élément | Contenu |
|---------|---------|
| **Utilisateur** | « Rédige un email de plainte pour un client » |
| **Réponse LLM attendue** | `{ "sql": null, "explication": "La demande porte sur la rédaction d’un courrier et non sur une interrogation de la base de données ; aucune requête SQL n’est applicable." }` |
| **Interprétation** | Le prompt système impose de renvoyer `sql` nul lorsque la question n’est pas adressable par la base. |

---

## 9. Guide d’installation et de déploiement

### 9.1. Prérequis

- Python 3.10 ou supérieur  
- MySQL Server 8.x (ou équivalent compatible)  
- Compte OpenAI avec clé API (pour le chat LLM)  
- `pip` pour l’installation des dépendances

### 9.2. Installation locale

1. **Cloner ou copier** le dépôt du projet.  
2. **Créer la base** :  
   `mysql -u root -p < schema.sql`  
3. **Configurer les variables** : copier `.env.example` vers `.env` et renseigner `DB_*`, `OPENAI_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`.  
4. **Installer les paquets** :  
   `pip install -r requirements.txt`  
5. **Lancer le serveur** :  
   `python app.py`  
   ou  
   `uvicorn app:app --host 0.0.0.0 --port 8000`  
6. **Accéder à l’interface** : ouvrir l’URL du serveur (fichiers statiques servis depuis `static/` si le montage activé).

### 9.3. Déploiement sur Railway (exemple)

1. Créer un projet sur Railway et lier le dépôt Git.  
2. Ajouter une **base MySQL** (plugin Railway) ou un fournisseur externe ; renseigner `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` dans les variables du service applicatif.  
3. Définir `OPENAI_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`.  
4. Utiliser le **Procfile** (`web: uvicorn app:app --host 0.0.0.0 --port $PORT`) ou la commande `startCommand` du fichier `railway.json`.  
5. Railway injecte la variable `PORT` ; le conteneur Docker optionnel (`Dockerfile`) utilise `PORT` avec repli sur 8000 en local.  
6. Vérifier le endpoint `/health` après déploiement.

### 9.4. Docker (optionnel)

- **Build** : `docker build -t transpobot .`  
- **Run** : passer les variables d’environnement (`-e DB_HOST=...`) et exposer le port publié.

---

## 10. Tests réalisés et résultats

### 10.1. Tests manuels API

| Test | Procédure | Résultat attendu |
|------|-----------|------------------|
| Santé | `GET /health` | JSON `status: ok` |
| Statistiques | `GET /api/stats` | Objet JSON avec compteurs et `recette_totale` |
| Liste véhicules | `GET /api/vehicules` | Tableau JSON des véhicules |
| Chat | `POST /api/chat` avec JSON `{"question":"..."}` | Réponse avec `answer`, `sql`, `data` ou erreur contrôlée |
| Lecture interdite | Envoyer SQL avec `DELETE` via le flux chat (si le LLM le produisait) | **403** côté `execute_query` |

### 10.2. Tests interface

- **Navigation** entre onglets : chargement des listes et affichage des badges.  
- **Responsive** : réduction de la largeur de fenêtre ; vérification du défilement horizontal des tableaux.  
- **Spinner** : visibilité pendant les requêtes `fetch`.

### 10.3. Tests de base de données

- Exécution du script `schema.sql` et contrôle des **clés étrangères** (insertion de trajets avec identifiants valides).  
- Vérification des **données de test** (véhicules, chauffeurs, lignes, trajets, incidents).

### 10.4. Synthèse

Les tests confirment la **cohérence** entre le MLD, l’API et l’interface. Les erreurs de connexion MySQL sont renvoyées de façon **explicite** (HTTP 503), ce qui facilite le diagnostic en environnement de production.

### 10.5. Matrice de tests fonctionnels (récapitulatif)

| ID | Fonctionnalité | Méthode / chemin | Critère de succès |
|----|----------------|------------------|-------------------|
| TF-01 | Affichage tableau de bord | Interface + `GET /api/stats` | Cinq indicateurs cohérents avec la base |
| TF-02 | Liste véhicules avec statut | Onglet + `GET /api/vehicules` | Badges conformes aux valeurs ENUM |
| TF-03 | Liste chauffeurs | Onglet + `GET /api/chauffeurs` | Jointure optionnelle véhicule |
| TF-04 | Liste incidents | Onglet + `GET /api/incidents` | Présence ligne, chauffeur, gravité |
| TF-05 | Chat Text-to-SQL | `POST /api/chat` | Réponse JSON avec données ou explication sans SQL |
| TF-06 | Blocage requête dangereuse | Simulation / test manuel | Code HTTP 403 si mots-clés interdits |
| TF-07 | Création ressource | `POST /api/vehicules` ou `chauffeurs` | Code 200 et identifiant retourné |
| TF-08 | Health check déploiement | `GET /health` | Statut OK pour orchestrateurs |

---

## 11. Difficultés rencontrées et solutions

| Difficulté | Solution mise en œuvre |
|------------|-------------------------|
| **Hallucinations SQL** du LLM (syntaxe ou noms de colonnes) | Prompt système + schéma rappelé dans `DB_SCHEMA` ; `temperature=0` ; messages d’erreur MySQL remontés à l’utilisateur. |
| **Risque d’injection ou de DML** via le chat | Double barrière : consigne « SELECT uniquement » + filtrage regex côté serveur dans `execute_query`. |
| **CORS et origine** du frontend | Middleware CORS permissif en développement ; en production, restreindre `allow_origins` au domaine du front. |
| **Montage StaticFiles** à la racine | Enregistrement du `mount` **après** les routes API pour préserver `/api/*` et `/docs`. |
| **Déploiement** (PORT, variables) | Procfile et `railway.json` alignés sur `uvicorn` et `$PORT` ; variables sensibles hors dépôt. |
| **Parsing de la réponse LLM** | Extraction du premier objet JSON par expression régulière ; en cas d’échec, erreur 500 côté chat — amélioration possible : schéma JSON strict (mode *structured output*) si le fournisseur le permet. |
| **Concurrence des chargements** | Compteur de requêtes pour l’overlay « chargement » côté frontend afin d’éviter un clignotement si plusieurs `fetch` se terminent à des instants différents. |

---

## 12. Conclusion et perspectives

### 12.1. Bilan

Le projet **TranspoBot** démontre l’intégration d’un **système d’information relationnel** (MySQL) avec une **API moderne** (FastAPI) et une couche d’**intelligence artificielle** (Text-to-SQL). L’architecture respecte une séparation des responsabilités : le frontend consomme des services REST, le backend isole les règles de sécurité et la persistance, et le LLM reste un **assistant** soumis à des garde-fous techniques.

### 12.2. Perspectives

- **Authentification et rôles** (JWT, comptes gestionnaires / lecture seule).  
- **Journalisation** des requêtes SQL générées pour audit.  
- **Fine-tuning** ou **RAG** (recherche vectorielle sur la documentation métier) pour améliorer la précision des jointures.  
- **Tableaux de bord avancés** (graphiques, export CSV).  
- **Tests automatisés** (pytest, tests de charge sur `/api/chat`).

---

## Annexe A — Texte intégral du prompt système (référence code)

Le contenu ci-dessous correspond à la logique du prompt système défini dans `app.py` (variables `DB_SCHEMA` et `SYSTEM_PROMPT`). Il est reproduit à des fins documentaires ; toute évolution ultérieure du code doit être reflétée dans cette annexe lors des versions du rapport.

```
Tu es TranspoBot, l'assistant intelligent de la compagnie de transport.
Tu aides les gestionnaires à interroger la base de données en langage naturel.

[Description des tables : vehicules, chauffeurs, lignes, tarifs, trajets, incidents — voir dictionnaire de données.]

RÈGLES IMPORTANTES :
1. Génère UNIQUEMENT des requêtes SELECT (pas de INSERT, UPDATE, DELETE, DROP).
2. Réponds TOUJOURS en JSON avec ce format :
   {"sql": "SELECT ...", "explication": "Ce que fait la requête"}
3. Si la question ne peut pas être répondue avec SQL, réponds :
   {"sql": null, "explication": "Explication de pourquoi"}
4. Utilise des alias clairs dans les requêtes.
5. Limite les résultats à 100 lignes maximum avec LIMIT.
```

---

## Annexe B — Schéma physique (référence)

Le fichier `schema.sql` du dépôt constitue la **référence normative** du schéma physique (types, contraintes, jeu de données de test). Il doit être joint au rapport en annexe PDF ou en lien dépôt selon les consignes de l’enseignant.

---

## 13. Bibliographie et webographie

- FastAPI. Documentation officielle. https://fastapi.tiangolo.com/  
- Oracle MySQL. Documentation MySQL 8.0. https://dev.mysql.com/doc/  
- OpenAI. Documentation API. https://platform.openai.com/docs  
- Uvicorn. Serveur ASGI. https://www.uvicorn.org/  
- Cardon, G. et al. *Merise* — méthodes de conception (MCD, MLD, MPD), ressources pédagogiques GLSi (support de cours ESP/UCAD).  

---

*Fin du rapport — TranspoBot, projet GLSi L3 ESP/UCAD.*
