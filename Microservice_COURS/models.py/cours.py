# models/cours.py

from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class CoursCreate(BaseModel):
    """Données nécessaires pour créer un cours"""
    titre: str
    description: str
    matiere: str

class CoursResponse(BaseModel):
    """Ce que le serveur retourne après création d'un cours"""
    id: str
    titre: str
    description: str
    matiere: str
    enseignant_id: str
    enseignant_nom: str
    fichier_nom: str
    fichier_url: Optional[str] = None
    taille_fichier: int
    date_creation: datetime