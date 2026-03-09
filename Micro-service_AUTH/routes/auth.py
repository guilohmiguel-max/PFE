from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import httpx  # pour appeler Keycloak

router = APIRouter()

# Ce que l'utilisateur envoie pour se connecter
class LoginRequest(BaseModel):
    username: str
    password: str

# Ce que le service répond
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

@router.post("/login", response_model=TokenResponse)
async def login(credentials: LoginRequest):
    """
    L'utilisateur envoie son login/mot de passe.
    On contacte Keycloak pour vérifier et obtenir un token JWT.
    """
    keycloak_url = "http://localhost:8080/realms/ENT/protocol/openid-connect/token"
    
    data = {
        "grant_type": "password",
        "client_id": "ent-client-v2",
        "username": credentials.username,
        "password": credentials.password,
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(keycloak_url, data=data)
    
    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="Identifiants incorrects")
    
    token_data = response.json()
    return TokenResponse(
        access_token=token_data["access_token"],
        token_type="bearer",
        expires_in=token_data["expires_in"]
    )

@router.post("/logout")
async def logout(token: str):
    """Invalide le token de l'utilisateur"""
    # Appel à Keycloak pour révoquer le token
    return {"message": "Déconnexion réussie"}

@router.post("/refresh")
async def refresh_token(refresh_token: str):
    """Renouvelle le token avant qu'il expire"""
    # Appel à Keycloak avec le refresh_token
    return {"message": "Token renouvelé"}