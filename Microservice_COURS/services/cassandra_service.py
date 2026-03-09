# services/cassandra_service.py

from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
import uuid
from datetime import datetime
from config import CASSANDRA_HOSTS, CASSANDRA_KEYSPACE

# Connexion à Cassandra
cluster = Cluster(CASSANDRA_HOSTS)
session = cluster.connect()

def initialiser_base():
    """
    Crée le keyspace et les tables si elles n'existent pas.
    """
    # Créer le keyspace
    session.execute(f"""
        CREATE KEYSPACE IF NOT EXISTS {CASSANDRA_KEYSPACE}
        WITH replication = {{'class': 'SimpleStrategy', 'replication_factor': 1}}
    """)
    
    session.set_keyspace(CASSANDRA_KEYSPACE)
    
    # Créer la table des cours
    session.execute("""
        CREATE TABLE IF NOT EXISTS cours (
            id UUID PRIMARY KEY,
            titre TEXT,
            description TEXT,
            matiere TEXT,
            enseignant_id TEXT,
            enseignant_nom TEXT,
            fichier_nom TEXT,
            taille_fichier INT,
            date_creation TIMESTAMP,
            actif BOOLEAN
        )
    """)
    
    print("✅ Base de données initialisée")

def creer_cours(titre: str, description: str, matiere: str, 
                enseignant_id: str, enseignant_nom: str, 
                fichier_nom: str, taille_fichier: int) -> str:
    """
    Insère un nouveau cours dans Cassandra.
    Retourne l'ID du cours créé.
    """
    session.set_keyspace(CASSANDRA_KEYSPACE)
    cours_id = uuid.uuid4()
    
    session.execute("""
        INSERT INTO cours (id, titre, description, matiere, enseignant_id, 
                          enseignant_nom, fichier_nom, taille_fichier, 
                          date_creation, actif)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (cours_id, titre, description, matiere, enseignant_id, 
          enseignant_nom, fichier_nom, taille_fichier, datetime.now(), True))
    
    print(f"✅ Cours créé avec ID: {cours_id}")
    return str(cours_id)

def lister_cours(matiere: str = None) -> list:
    """
    Récupère tous les cours, avec filtre optionnel par matière.
    """
    session.set_keyspace(CASSANDRA_KEYSPACE)
    
    if matiere:
        rows = session.execute(
            "SELECT * FROM cours WHERE matiere=%s AND actif=true ALLOW FILTERING",
            (matiere,)
        )
    else:
        rows = session.execute("SELECT * FROM cours WHERE actif=true ALLOW FILTERING")
    
    return list(rows)

def get_cours_par_id(cours_id: str):
    """Récupère un cours par son ID"""
    session.set_keyspace(CASSANDRA_KEYSPACE)
    
    row = session.execute(
        "SELECT * FROM cours WHERE id=%s",
        (uuid.UUID(cours_id),)
    ).one()
    
    return row

def supprimer_cours(cours_id: str):
    """Marque un cours comme inactif (suppression logique)"""
    session.set_keyspace(CASSANDRA_KEYSPACE)
    session.execute(
        "UPDATE cours SET actif=false WHERE id=%s",
        (uuid.UUID(cours_id),)
    )
    print(f"✅ Cours {cours_id} marqué comme supprimé")