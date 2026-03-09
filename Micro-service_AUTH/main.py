from fastapi import FastAPI
from routes import auth  # , users  ← commenté temporairement

app = FastAPI(title="Microservice Auth", version="1.0")

# On enregistre seulement auth pour l'instant
app.include_router(auth.router, prefix="/auth", tags=["Authentification"])

# Cette ligne est commentée car users.py n'est pas prêt
# app.include_router(users.router, prefix="/users", tags=["Utilisateurs"])

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "auth"}
