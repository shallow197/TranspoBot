"""
TranspoBot — Squelette Backend FastAPI
Projet GLSi L3 — ESP/UCAD
"""

import json
from datetime import date
from pathlib import Path
from typing import Any, Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import httpx
import mysql.connector
import os
import re
from dotenv import load_dotenv
load_dotenv()
from pydantic import BaseModel, Field

app = FastAPI(title="TranspoBot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Configuration ──────────────────────────────────────────────
DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "user":     os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "transpobot"),
    "charset":  "utf8mb4",
    "collation": "utf8mb4_unicode_ci",
    "use_unicode": True,
    # Force la session côté serveur (client / résultats en utf8mb4)
    "init_command": "SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci",
}

LLM_API_KEY  = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL    = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")

# Répertoire des fichiers statiques (index.html, assets) — chemin absolu pour Docker / Railway
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

# Motifs SQL interdits en lecture (requêtes générées / execute_query uniquement)
_FORBIDDEN_READ_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP)\b",
    re.IGNORECASE,
)

# ── Schéma de la base (pour le prompt système) ─────────────────
DB_SCHEMA = """
Tables MySQL disponibles :

vehicules(id, immatriculation, type[bus/minibus/taxi], capacite, statut[actif/maintenance/hors_service], kilometrage, date_acquisition)
chauffeurs(id, nom, prenom, telephone, numero_permis, categorie_permis, disponibilite, vehicule_id, date_embauche)
lignes(id, code, nom, origine, destination, distance_km, duree_minutes)
tarifs(id, ligne_id, type_client[normal/etudiant/senior], prix)
trajets(id, ligne_id, chauffeur_id, vehicule_id, date_heure_depart, date_heure_arrivee, statut[planifie/en_cours/termine/annule], nb_passagers, recette)
incidents(id, trajet_id, type[panne/accident/retard/autre], description, gravite[faible/moyen/grave], date_incident, resolu)
"""

SYSTEM_PROMPT = f"""Tu es TranspoBot, l'assistant intelligent de la compagnie de transport.
Tu aides les gestionnaires à interroger la base de données en langage naturel.

{DB_SCHEMA}

RÈGLES IMPORTANTES :
1. Génère UNIQUEMENT des requêtes SELECT (pas de INSERT, UPDATE, DELETE, DROP).
2. Réponds TOUJOURS en JSON avec ce format :
   {{"sql": "SELECT ...", "explication": "..."}}
   Le champ "explication" doit être une phrase courte et naturelle en français qui ANNONCE le résultat attendu (comme une phrase d'introduction ou de titre de réponse), formulée AVANT toute exécution : ce n'est PAS une description technique de la requête SQL (évite "cette requête compte…", "sélection des enregistrements où…", etc.).
   Les chiffres et détails concrets viendront des lignes retournées par le SELECT ; ne les invente pas dans "explication".
   Exemples de bonnes "explication" :
   - "La recette totale de mars 2026 est :"
   - "Le chauffeur avec le plus de trajets est :"
   - "Il y a … trajets terminés cette semaine." (sans inventer le chiffre ; la valeur viendra des données)
   - "Les véhicules en maintenance sont :"
   La réponse finale présentée à l'utilisateur sera construite ainsi : la requête SQL exécutée, une virgule, l'explication, deux-points, puis le résultat renvoyé par la base (tu ne mets pas les chiffres dans "explication").
3. Si la question ne peut pas être répondue avec SQL, réponds :
   {{"sql": null, "explication": "Explication de pourquoi"}}
4. Utilise des alias clairs dans les requêtes.
5. Limite les résultats à 100 lignes maximum avec LIMIT.
"""

# ── Connexion MySQL ────────────────────────────────────────────
def get_db():
    """Ouvre une connexion MySQL (lève mysql.connector.Error si échec)."""
    conn = mysql.connector.connect(**DB_CONFIG)
    try:
        conn.set_charset_collation("utf8mb4", "utf8mb4_unicode_ci")
    except (AttributeError, mysql.connector.Error):
        pass
    return conn


def maybe_repair_utf8_mojibake(s: str) -> str:
    """
    Corrige le cas classique où des octets UTF-8 ont été interprétés comme Latin-1
    (affichage type « ThiÃ¨s » au lieu de « Thiès »). Les chaînes déjà correctes
    restent inchangées (échec silencieux du réencodage).
    """
    if not isinstance(s, str) or not s:
        return s
    try:
        repaired = s.encode("latin1").decode("utf8")
    except (UnicodeDecodeError, UnicodeEncodeError):
        return s
    return repaired if repaired != s else s


def _repair_row_strings(row: dict[str, Any]) -> dict[str, Any]:
    return {k: maybe_repair_utf8_mojibake(v) if isinstance(v, str) else v for k, v in row.items()}


def execute_query(sql: str) -> list[dict[str, Any]]:
    """
    Exécute une requête en lecture seule.
    Bloque INSERT / UPDATE / DELETE / DROP (403).
    Gère les erreurs de connexion et d'exécution (503).
    """
    if _FORBIDDEN_READ_SQL.search(sql):
        raise HTTPException(
            status_code=403,
            detail="Seules les requêtes de lecture (SELECT) sont autorisées ; "
            "INSERT, UPDATE, DELETE et DROP sont interdits.",
        )
    conn = None
    cursor = None
    try:
        conn = get_db()
    except mysql.connector.Error as e:
        raise HTTPException(
            status_code=503,
            detail=f"Connexion à la base MySQL impossible : {e}",
        )
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql)
        rows = cursor.fetchall()
        return [_repair_row_strings(r) for r in rows]
    except mysql.connector.Error as e:
        raise HTTPException(
            status_code=503,
            detail=f"Erreur lors de l'exécution de la requête SQL : {e}",
        )
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


def format_chat_result(data: list[dict[str, Any]]) -> str:
    """Partie « résultat » après « : » dans la réponse chat (texte unique)."""
    if not data:
        return "(aucun résultat)"
    if len(data) == 1 and len(data[0]) == 1:
        v = list(data[0].values())[0]
        return "" if v is None else str(v)
    return json.dumps(data, ensure_ascii=False, default=str)


def execute_insert(sql: str, params: tuple) -> int:
    """
    INSERT paramétré : commit et retourne lastrowid.
    Erreurs MySQL → 400 (données invalides) ou 503 (serveur / connexion).
    """
    conn = None
    cursor = None
    try:
        conn = get_db()
    except mysql.connector.Error as e:
        raise HTTPException(
            status_code=503,
            detail=f"Connexion à la base MySQL impossible : {e}",
        )
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()
        return cursor.lastrowid or 0
    except mysql.connector.Error as e:
        if conn is not None:
            conn.rollback()
        raise HTTPException(
            status_code=400,
            detail=f"Impossible d'enregistrer les données : {e}",
        )
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


# ── Appel LLM ─────────────────────────────────────────────────
async def ask_llm(question: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{LLM_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": LLM_MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user",   "content": question},
                ],
                "temperature": 0,
            },
            timeout=30,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        # Extraire le JSON de la réponse
        match = re.search(r'\{.*\}', content, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError("Réponse LLM invalide")

# ── Routes API ─────────────────────────────────────────────────
class ChatMessage(BaseModel):
    question: str


class VehiculeCreate(BaseModel):
    """Corps attendu pour créer un véhicule."""
    immatriculation: str = Field(..., max_length=20)
    type: Literal["bus", "minibus", "taxi"]
    capacite: int = Field(..., ge=1)
    statut: Literal["actif", "maintenance", "hors_service"] = "actif"
    kilometrage: int = Field(default=0, ge=0)
    date_acquisition: Optional[date] = None


class ChauffeurCreate(BaseModel):
    """Corps attendu pour créer un chauffeur."""
    nom: str = Field(..., max_length=100)
    prenom: str = Field(..., max_length=100)
    telephone: Optional[str] = Field(None, max_length=20)
    numero_permis: str = Field(..., max_length=30)
    categorie_permis: Optional[str] = Field(None, max_length=5)
    disponibilite: bool = True
    vehicule_id: Optional[int] = None
    date_embauche: Optional[date] = None


@app.post("/api/chat")
async def chat(msg: ChatMessage):
    """Point d'entrée principal : question → SQL → résultats"""
    try:
        llm_response = await ask_llm(msg.question)
        sql = llm_response.get("sql")
        explication = llm_response.get("explication", "")

        if not sql:
            return {"answer": explication, "data": [], "sql": None}

        data = execute_query(sql)
        result_str = format_chat_result(data)
        exp = (explication or "").strip().rstrip(" :")
        answer = f"{sql},\n{exp}: {result_str}"
        return {
            "answer": answer,
            "data": data,
            "sql": sql,
            "count": len(data),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
def get_stats():
    """Tableau de bord — statistiques rapides"""
    stats = {}
    queries = {
        "total_trajets":    "SELECT COUNT(*) as n FROM trajets WHERE statut='termine'",
        "trajets_en_cours": "SELECT COUNT(*) as n FROM trajets WHERE statut='en_cours'",
        "vehicules_actifs": "SELECT COUNT(*) as n FROM vehicules WHERE statut='actif'",
        "incidents_ouverts":"SELECT COUNT(*) as n FROM incidents WHERE resolu=FALSE",
        "recette_totale":   "SELECT COALESCE(SUM(recette),0) as n FROM trajets WHERE statut='termine'",
    }
    for key, sql in queries.items():
        result = execute_query(sql)
        stats[key] = result[0]["n"] if result else 0
    return stats

@app.get("/api/vehicules")
def get_vehicules():
    return execute_query("SELECT * FROM vehicules ORDER BY immatriculation")

@app.get("/api/chauffeurs")
def get_chauffeurs():
    return execute_query("""
        SELECT c.*, v.immatriculation
        FROM chauffeurs c
        LEFT JOIN vehicules v ON c.vehicule_id = v.id
        ORDER BY c.nom
    """)

@app.get("/api/trajets/recent")
def get_trajets_recent():
    return execute_query("""
        SELECT t.*, l.nom as ligne, ch.nom as chauffeur_nom,
               v.immatriculation
        FROM trajets t
        JOIN lignes l ON t.ligne_id = l.id
        JOIN chauffeurs ch ON t.chauffeur_id = ch.id
        JOIN vehicules v ON t.vehicule_id = v.id
        ORDER BY t.date_heure_depart DESC
        LIMIT 20
    """)


@app.get("/api/incidents")
def get_incidents():
    """
    Liste tous les incidents avec le trajet associé et le chauffeur
    (jointures sur trajets et chauffeurs ; ligne en contexte).
    """
    return execute_query("""
        SELECT
            i.id,
            i.trajet_id,
            i.type AS incident_type,
            i.description,
            i.gravite,
            i.date_incident,
            i.resolu,
            i.created_at AS incident_created_at,
            t.ligne_id,
            t.chauffeur_id,
            t.vehicule_id,
            t.date_heure_depart,
            t.date_heure_arrivee,
            t.statut AS trajet_statut,
            t.nb_passagers,
            t.recette,
            ch.nom AS chauffeur_nom,
            ch.prenom AS chauffeur_prenom,
            ch.telephone AS chauffeur_telephone,
            l.code AS ligne_code,
            l.nom AS ligne_nom
        FROM incidents i
        JOIN trajets t ON i.trajet_id = t.id
        JOIN chauffeurs ch ON t.chauffeur_id = ch.id
        JOIN lignes l ON t.ligne_id = l.id
        ORDER BY i.date_incident DESC
    """)


@app.get("/api/lignes")
def get_lignes():
    """
    Toutes les lignes avec leurs tarifs regroupés par ligne.
    """
    rows = execute_query("""
        SELECT
            l.id,
            l.code,
            l.nom,
            l.origine,
            l.destination,
            l.distance_km,
            l.duree_minutes,
            t.id AS tarif_id,
            t.type_client,
            t.prix
        FROM lignes l
        LEFT JOIN tarifs t ON t.ligne_id = l.id
        ORDER BY l.id, t.type_client
    """)
    # Construction d'une liste de lignes avec sous-liste tarifs
    par_ligne: dict[int, dict[str, Any]] = {}
    for row in rows:
        lid = row["id"]
        if lid not in par_ligne:
            par_ligne[lid] = {
                "id": row["id"],
                "code": row["code"],
                "nom": row["nom"],
                "origine": row["origine"],
                "destination": row["destination"],
                "distance_km": float(row["distance_km"]) if row["distance_km"] is not None else None,
                "duree_minutes": row["duree_minutes"],
                "tarifs": [],
            }
        if row.get("tarif_id") is not None:
            par_ligne[lid]["tarifs"].append({
                "id": row["tarif_id"],
                "type_client": row["type_client"],
                "prix": float(row["prix"]) if row["prix"] is not None else None,
            })
    return list(par_ligne.values())


@app.post("/api/vehicules")
def create_vehicule(payload: VehiculeCreate):
    """Crée un véhicule (INSERT paramétré)."""
    sql = """
        INSERT INTO vehicules (immatriculation, type, capacite, statut, kilometrage, date_acquisition)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    new_id = execute_insert(
        sql,
        (
            payload.immatriculation,
            payload.type,
            payload.capacite,
            payload.statut,
            payload.kilometrage,
            payload.date_acquisition,
        ),
    )
    return {"id": new_id, "message": "Véhicule créé avec succès."}


@app.post("/api/chauffeurs")
def create_chauffeur(payload: ChauffeurCreate):
    """Crée un chauffeur (INSERT paramétré)."""
    sql = """
        INSERT INTO chauffeurs (nom, prenom, telephone, numero_permis, categorie_permis, disponibilite, vehicule_id, date_embauche)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    new_id = execute_insert(
        sql,
        (
            payload.nom,
            payload.prenom,
            payload.telephone,
            payload.numero_permis,
            payload.categorie_permis,
            payload.disponibilite,
            payload.vehicule_id,
            payload.date_embauche,
        ),
    )
    return {"id": new_id, "message": "Chauffeur créé avec succès."}

@app.get("/health")
def health():
    return {"status": "ok", "app": "TranspoBot"}

# ── Fichiers statiques (interface web) ─────────────────────────
# Montage en dernier : les routes /api/* et /health restent prioritaires.
if STATIC_DIR.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=str(STATIC_DIR), html=True),
        name="static",
    )

# ── Lancement ─────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
