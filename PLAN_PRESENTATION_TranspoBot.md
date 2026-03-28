# Plan de présentation PowerPoint — TranspoBot

**Soutenance jury — Licence 3 GLSi, ESP/UCAD**  
**Cours :** Intégration de l’IA dans les systèmes d’information  
**Durée indicative :** 10–15 minutes (+ questions)  
**Nombre de slides :** 12

---

## Slide 1 — Titre / équipe

**Titre proposé :** *TranspoBot — Assistant IA pour la gestion de transport urbain (Text-to-SQL)*

**Points clés (à l’écran)**
- Nom du projet et sous-titre : Text-to-SQL · FastAPI · MySQL · GPT-4o-mini  
- Filière : GLSi L3 — ESP / UCAD  
- Cours : Intégration de l’IA dans les SI  
- **Membres de l’équipe** (noms) · **Encadrant :** Pr. Ahmath Bamba MBACKÉ  
- Date de soutenance  
- Logo ESP/UCAD (si autorisé) ou visuel bus / ville (icône simple)

**Visuels**
- Fond sobre (bleu #1a56db en bandeau ou dégradé léger, cohérent avec l’interface du projet)  
- Option : capture réduite de l’interface TranspoBot en filigran très léger (non obligatoire)

**Notes orateur**
- « Bonjour, nous présentons **TranspoBot**, une application web qui aide une compagnie de transport à **exploiter ses données** grâce à un **assistant conversationnel** : le gestionnaire pose des questions en français, le système traduit en **SQL** et affiche les résultats. »  
- « Notre stack : **FastAPI**, **MySQL**, et un modèle **GPT-4o-mini** via l’API OpenAI. »  
- « Nous vous montrons le contexte, l’architecture, la base de données, la partie **prompt engineering / sécurité**, une **démo**, le déploiement et nos retours d’expérience. »

---

## Slide 2 — Contexte & problématique

**Titre proposé :** *Pourquoi TranspoBot ?*

**Points clés**
- Données métier : flotte, chauffeurs, lignes, trajets, recettes, **incidents**  
- Stockage : base **relationnelle** (MySQL) — requêtes **SQL** nécessaires  
- **Frein** : tous les décideurs ne maîtrisent pas le SQL  
- **Idée** : langage naturel → **SELECT** généré par un LLM → résultats tabulaires  
- **Enjeu SI** : intégrer l’**IA** sans compromettre l’**intégrité** des données

**Visuels**
- Schéma très simple : *Question métier* → *Assistant IA* → *Base MySQL* → *Réponse*  
- Ou 3 pictogrammes : utilisateur / cerveau (IA) / base de données

**Notes orateur**
- « Les transporteurs gèrent beaucoup d’informations opérationnelles. Elles sont dans une base SQL, mais formuler une requête correcte prend du temps. »  
- « Nous utilisons un **grand modèle de langage** pour proposer du **Text-to-SQL**, tout en gardant le contrôle côté serveur : l’objectif du cours — **intégrer l’IA dans le SI** — est de coupler ce LLM à notre **système d’information** existant. »

---

## Slide 3 — Architecture technique

**Titre proposé :** *Architecture — Client, API, MySQL, LLM*

**Points clés**
- **Frontend** : HTML / CSS / JavaScript (vanilla), appels `fetch` à l’API REST  
- **Backend** : **FastAPI** (Python), **Uvicorn**  
- **Données** : **MySQL** (schéma `transpobot`)  
- **IA** : API **OpenAI** — modèle **gpt-4o-mini**, température 0  
- Flux principal : *question* → `/api/chat` → LLM → *SQL* → exécution MySQL → JSON au client  
- Fichiers statiques servis par FastAPI (`static/`) en déploiement unifié

**Visuels**
- **Schéma bloc** (reprendre celui du rapport) : Navigateur ↔ FastAPI ↔ MySQL ; branche FastAPI → HTTPS → OpenAI  
- Légende courte sur les ports / variables d’environnement (`DB_*`, `OPENAI_API_KEY`)

**Notes orateur**
- « Architecture **client-serveur** classique : le navigateur ne parle pas directement à MySQL, tout passe par **FastAPI**, ce qui permet de valider les entrées, d’appliquer les règles de sécurité et de journaliser si besoin. »  
- « L’appel au **LLM** est **asynchrone** côté Python ; les résultats SQL sont renvoyés en **JSON** pour alimenter le chat et les tableaux. »

---

## Slide 4 — Base de données (MCD / MLD)

**Titre proposé :** *Modèle de données — De Merise à MySQL*

**Points clés**
- **Entités principales** : Véhicule, Chauffeur, Ligne, Tarif, **Trajet** (exécution réelle), **Incident**  
- **Idée clé** : *Ligne* (offre commerciale) ≠ *Trajet* (course effectuée)  
- **MLD** : clés primaires `id` ; clés étrangères (`trajets` → ligne, chauffeur, véhicule ; `incidents` → trajet)  
- **Contraintes** : ENUM pour statuts, unicité immatriculation / permis / code ligne  
- Jeu de données de test pour la démo (`schema.sql`)

**Visuels**
- **Diagramme MCD** simplifié (Merise) : entités + cardinalités (1,n) si vous l’avez sous draw.io / StarUML  
- **Mini-tableau** : 6 tables — `vehicules`, `chauffeurs`, `lignes`, `tarifs`, `trajets`, `incidents`  
- Option : capture d’un extrait de `schema.sql` (2–3 `CREATE TABLE`)

**Notes orateur**
- « Nous avons modélisé le domaine avec un **MCD**, puis un **MLD** relationnel : les trajets portent la **recette** et les passagers ; les tarifs sont rattachés aux **lignes**. »  
- « Les **incidents** sont toujours liés à un **trajet**, ce qui assure la cohérence métier. »

---

## Slide 5 — Backend FastAPI & routes

**Titre proposé :** *API REST — Endpoints et rôle*

**Points clés**
- **Chat IA** : `POST /api/chat` — cœur Text-to-SQL  
- **Lecture** : `GET /api/stats`, `/api/vehicules`, `/api/chauffeurs`, `/api/trajets/recent`, `/api/incidents`, `/api/lignes`  
- **Écriture contrôlée** : `POST /api/vehicules`, `POST /api/chauffeurs` (corps JSON **Pydantic**, requêtes **paramétrées**)  
- **Santé** : `GET /health` (monitoring / Railway)  
- **Documentation auto** : `/docs` (Swagger) — utile pour le jury technique

**Visuels**
- **Tableau** 3 colonnes : Méthode | Route | Rôle (1 ligne par groupe de routes)  
- Capture **Swagger UI** (`/docs`) montrant 2–3 endpoints

**Notes orateur**
- « FastAPI nous donne la **validation** des données et la **doc OpenAPI** gratuitement. »  
- « Les routes **GET** alimentent le tableau de bord et les onglets ; le **chat** utilise une seule route **POST** avec la question en JSON. »  
- « Les créations passent par des **INSERT paramétrés**, pas par le LLM. »

---

## Slide 6 — Prompt engineering & sécurité

**Titre proposé :** *Intégration IA — Prompt système et garde-fous*

**Points clés**
- **Rôle** du modèle : produire **uniquement** du JSON `{ "sql", "explication" }` avec un **SELECT**  
- **Schéma** des tables injecté dans le prompt (`DB_SCHEMA`)  
- **Règles** : pas d’INSERT/UPDATE/DELETE/DROP ; `LIMIT 100` ; `temperature = 0`  
- **Double barrière** : consigne LLM **+** filtre serveur (`execute_query` : regex interdit INSERT, UPDATE, DELETE, DROP → **403**)  
- Principe : **ne jamais** faire confiance au seul prompt pour la sécurité

**Visuels**
- **Deux colonnes** : *Côté prompt* | *Côté serveur*  
- Mini extrait du **prompt** (3–4 lignes floutées si clé API ailleurs)  
- Icône cadenas + mention **403** / lecture seule

**Notes orateur**
- « Le **prompt engineering** oriente le modèle, mais en **production** on duplique les règles : si le LLM renvoie un mot-clé dangereux, **on n’exécute pas** la requête. »  
- « C’est exactement la problématique du cours : **intégrer l’IA** dans le SI **sans** donner au modèle le pouvoir de **détruire** la base. »

---

## Slide 7 — Démo : assistant conversationnel (chat)

**Titre proposé :** *Démonstration — Questions en langage naturel*

**Points clés**
- Saisie d’une question (ex. recette totale, véhicules en maintenance)  
- Affichage : **réponse textuelle**, **SQL** généré, **tableau** de résultats  
- Suggestions rapides (boutons) dans l’interface  
- (Si démo live) : 1 question préparée + 1 réponse du jury

**Visuels**
- **2 captures d’écran** :  
  - zone de chat avec question + bulle réponse  
  - zone « Résultats » avec tableau et extrait SQL  
- Flèches ou numéros ① ② pour guider le regard

**Notes orateur**
- « Ici le gestionnaire n’écrit pas de SQL : le modèle propose une requête **SELECT** que nous exécutons et affichons. »  
- « En live, nous pouvons tester une question du jury si elle reste dans le **périmètre** des tables. »

---

## Slide 8 — Tableau de bord & listes

**Titre proposé :** *Interface — Pilotage et consultation*

**Points clés**
- **Indicateurs** : trajets terminés / en cours, véhicules actifs, incidents ouverts, **recette totale** (FCFA)  
- **Onglets** : Véhicules (badges de statut), Chauffeurs, Incidents  
- **Trajets récents** avec statut coloré  
- UX : chargement (spinner), mise en page **responsive**

**Visuels**
- **Capture 1** : partie haute du tableau de bord (cartes statistiques)  
- **Capture 2** : onglet Véhicules ou Incidents avec tableau  
- Légende courte des couleurs (vert / orange / rouge)

**Notes orateur**
- « Au-delà du chat, l’application offre des **vues prêtes à l’emploi** pour le quotidien : indicateurs agrégés et listes détaillées depuis la même API. »  
- « La recette est calculée côté serveur à partir des **trajets terminés**. »

---

## Slide 9 — Déploiement

**Titre proposé :** *Mise en production — Variables et hébergement*

**Points clés**
- Cible exemple : **Railway** (ou équivalent : Render, VPS)  
- **Variables d’environnement** : `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `OPENAI_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`  
- Lancement : **Uvicorn** — `Procfile` / `railway.json`, port **`$PORT`**  
- Option **Docker** : image légère Python, copie `app.py` + `static/`  
- Fichiers statiques : dossier `static/` servi par FastAPI

**Visuels**
- **Schéma** minimal : Git → build → conteneur / Nixpacks → URL publique  
- Liste à puces des variables (icône clé pour les secrets)  
- Option : capture du dashboard Railway (masquer les secrets)

**Notes orateur**
- « Nous ne committons **pas** les secrets : tout est dans les variables d’environnement du fournisseur. »  
- « Le même binaire sert l’**API** et l’**interface** grâce au montage des fichiers statiques. »

---

## Slide 10 — Tests & résultats

**Titre proposé :** *Validation — Tests et constats*

**Points clés**
- **API** : `/health`, `/api/stats`, `/api/chat` — codes HTTP attendus (200, 403 si SQL interdit, 503 si BDD inaccessible)  
- **Interface** : navigation onglets, affichage FCFA, responsive  
- **Base** : chargement `schema.sql`, intégrité des clés étrangères  
- **Résultat** : cohérence **données ↔ API ↔ écrans**  
- Limites : précision du LLM sur jointures complexes ; pas de tests de charge exhaustifs dans le périmètre L3

**Visuels**
- **Tableau** : Type de test | Outil / méthode | Résultat (OK / note)  
- Petite capture **Postman** ou **curl** sur `/health` (optionnel)

**Notes orateur**
- « Nous avons validé manuellement les parcours critiques ; le **403** sur requête interdite a été vérifié pour la démo sécurité. »  
- « Les erreurs MySQL remontent clairement pour faciliter le **diagnostic** en déploiement. »

---

## Slide 11 — Difficultés & solutions

**Titre proposé :** *Retour d’expérience*

**Points clés**
- **Hallucinations SQL** → schéma dans le prompt + `temperature = 0` + messages d’erreur MySQL  
- **Sécurité Text-to-SQL** → filtre regex **en plus** du prompt  
- **Parsing JSON** LLM → extraction robuste ; piste : sortie JSON structurée API  
- **StaticFiles à la racine** → ordre des routes dans FastAPI  
- **Déploiement** : alignement `PORT`, variables BDD distantes

**Visuels**
- Format **2 colonnes** : Difficulté | Solution (4 lignes max)  
- Icône « leçon apprise » (optionnel)

**Notes orateur**
- « La partie la plus sensible n’est pas seulement technique : c’est d’**associer** flexibilité du LLM et **rigueur** du SI. »  
- « Nous avons privilégié des solutions **simples** et vérifiables pour un projet de licence. »

---

## Slide 12 — Conclusion & perspectives

**Titre proposé :** *Conclusion — Bilan et prolongements*

**Points clés**
- **Bilan** : SI relationnel + API moderne + **IA générative** utile et encadrée  
- **Apport pédagogique** : intégration concrète de l’IA (cours *Intégration de l’IA dans les SI*)  
- **Perspectives** : authentification / rôles, audit des requêtes générées, RAG sur doc métier, tests automatisés (pytest)  
- **Remerciements** au jury et à l’encadrant

**Visuels**
- 3 **puces courtes** « bilan » + 3 « perspectives »  
- Bandeau final avec **Merci / Questions ?** et mail ou lien dépôt (si autorisé)

**Notes orateur**
- « TranspoBot montre qu’on peut **démocratiser l’accès aux données** sans abandonner les bonnes pratiques de modélisation et de sécurité. »  
- « Nous remercions le jury et notre encadrant ; nous sommes disponibles pour vos **questions**. »

---

## Conseils de présentation (synthèse)

| Aspect | Recommandation |
|--------|----------------|
| Durée | ~1 min par slide en moyenne ; slides 7–8 pour la démo un peu plus longues |
| Démo | Prévoir un **plan B** (captures si réseau ou API indisponible) |
| Lisibilité | Police ≥ 24 pt pour le texte corps, peu de mots par slide |
| Cohérence visuelle | Réutiliser le bleu #1a56db du projet |
| QCM jury | Architecture, sécurité Text-to-SQL, différence Ligne / Trajet, rôle de FastAPI |

---

*Document généré pour le projet TranspoBot — GLSi L3 ESP/UCAD.*
