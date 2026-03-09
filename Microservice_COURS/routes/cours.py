# routes/cours.py

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import httpx
from config import KEYCLOAK_URL, REALM
from services.minio_service import uploader_fichier, generer_lien_telechargement, supprimer_fichier
from services.cassandra_service import creer_cours, lister_cours, supprimer_cours

router = APIRouter()
security = HTTPBearer()

# ── Fonction pour vérifier le token ──
async def verify_token(token: str):
    """Vérifie que le token JWT est valide"""
    print(f"🔍 Vérification du token...")
    print(f"🔑 Token reçu (premiers 50 chars): {token[:50]}...")
    print(f"🌐 URL Keycloak: {KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/userinfo")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/userinfo",
                headers={"Authorization": f"Bearer {token}"}
            )
        
        print(f"📊 Status Code: {response.status_code}")
        print(f"📄 Response Body: {response.text[:200]}")
        
        if response.status_code != 200:
            print(f"❌ ERREUR - Token invalide")
            raise HTTPException(status_code=401, detail=f"Token invalide - Keycloak dit: {response.text}")
        
        print(f"✅ Token valide !")
        return response.json()
    
    except Exception as e:
        print(f"💥 Exception lors de la vérification: {type(e).__name__}: {str(e)}")
        raise HTTPException(status_code=401, detail=f"Erreur vérification: {str(e)}")


#Maintenant retestez l'upload


# ── Routes ──
@router.post("/upload")
async def uploader_cours(
    titre: str = Form(...),
    description: str = Form(...),
    matiere: str = Form(...),
    fichier: UploadFile = File(...),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Upload un cours (fichier + métadonnées)"""
    # Vérifier le token
    user = await verify_token(credentials.credentials)
    
    # Vérifier le type de fichier
    types_autorises = [
        "application/pdf", 
        "video/mp4", 
        "application/zip",
        "application/vnd.ms-powerpoint",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    ]
    
    if fichier.content_type not in types_autorises:
        raise HTTPException(400, "Seuls PDF, MP4, ZIP et PowerPoint sont acceptés")
    
    # Lire le fichier
    contenu = await fichier.read()
    
    # Vérifier la taille (max 500MB)
    if len(contenu) > 500 * 1024 * 1024:
        raise HTTPException(400, "Fichier trop grand (max 500MB)")
    
    # Upload vers MinIO
    nom_fichier = uploader_fichier(contenu, fichier.filename, fichier.content_type)
    
    # Sauvegarde dans Cassandra
    cours_id = creer_cours(
        titre=titre,
        description=description,
        matiere=matiere,
        enseignant_id=user["sub"],
        enseignant_nom=user.get("preferred_username", "Inconnu"),
        fichier_nom=nom_fichier,
        taille_fichier=len(contenu)
    )
    
    return {
        "message": "Cours ajouté avec succès",
        "cours_id": cours_id,
        "fichier": nom_fichier
    }

@router.get("/liste")
async def liste_cours(
    matiere: str = None,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Liste tous les cours disponibles"""
    await verify_token(credentials.credentials)
    
    cours = lister_cours(matiere)
    
    return {
        "total": len(cours),
        "cours": [dict(c._asdict()) for c in cours]
    }

@router.delete("/{cours_id}")
async def delete_cours(
    cours_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Supprime un cours"""
    await verify_token(credentials.credentials)
    supprimer_cours(cours_id)
    return {"message": "Cours supprimé"}