import httpx
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

KEYCLOAK_URL = "http://keycloak:8080"
REALM = "ENT"

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Vérifie que le token JWT est valide.
    Cette fonction est utilisée dans TOUS les autres microservices.
    """
    token = credentials.credentials
    
    # On demande à Keycloak de vérifier le token
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/userinfo",
            headers={"Authorization": f"Bearer {token}"}
        )
    
    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")
    
    return response.json()  # Retourne les infos de l'utilisateur

def check_role(required_role: str):
    """Vérifie qu'un utilisateur a le bon rôle (étudiant, enseignant, admin)"""
    async def role_checker(user_info = Depends(verify_token)):
        roles = user_info.get("realm_access", {}).get("roles", [])
        if required_role not in roles:
            raise HTTPException(status_code=403, detail=f"Rôle '{required_role}' requis")
        return user_info
    return role_checker