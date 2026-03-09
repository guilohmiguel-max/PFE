# main.py

from fastapi import FastAPI 
from routes import cours # Importer les routes du module cours
from services import cassandra_service, minio_service # Importer les services pour les initialiser au démarrage

app = FastAPI(title="Microservice Cours", version="1.0") # Création de l'application FastAPI avec un titre et une version

# Initialiser les services au démarrage
@app.on_event("startup")
def startup(): 
    print("🚀 Démarrage du microservice Cours...")  
    cassandra_service.initialiser_base()
    minio_service.initialiser_bucket() # Assurer que le bucket MinIO est prêt au démarrage
    print("✅ Services initialisés")

# Enregistrer les routes
app.include_router(cours.router, prefix="/cours", tags=["Cours"]) # Toutes les routes du module cours seront accessibles sous le préfixe /cours

@app.get("/health") # Endpoint de santé pour vérifier que le service est opérationnel
def health_check(): # Simple health check endpoint
    return {"status": "ok", "service": "cours"} # Retourne un message indiquant que le service est en bonne santé