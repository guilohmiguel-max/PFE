# services/minio_service.py

from minio import Minio
from minio.error import S3Error
import uuid
import io
from config import MINIO_ENDPOINT, MINIO_ACCESS_KEY, MINIO_SECRET_KEY, MINIO_SECURE, BUCKET_NAME

# Connexion à MinIO
minio_client = Minio(
    MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=MINIO_SECURE
)

def initialiser_bucket():
    """Crée le bucket si il n'existe pas"""
    try:
        if not minio_client.bucket_exists(BUCKET_NAME):
            minio_client.make_bucket(BUCKET_NAME)
            print(f"✅ Bucket '{BUCKET_NAME}' créé")
        else:
            print(f"✅ Bucket '{BUCKET_NAME}' existe déjà")
    except S3Error as e:
        print(f"❌ Erreur lors de la création du bucket: {e}")
        raise

def uploader_fichier(fichier_contenu: bytes, nom_original: str, type_mime: str) -> str:
    """
    Envoie un fichier vers MinIO et retourne le nom unique.
    """
    initialiser_bucket()
    
    # Générer un nom unique
    extension = nom_original.split(".")[-1] if "." in nom_original else "bin"
    nom_unique = f"{uuid.uuid4()}-{nom_original}"
    
    # Créer un stream depuis les bytes
    fichier_stream = io.BytesIO(fichier_contenu)
    
    # Upload vers MinIO
    minio_client.put_object(
        BUCKET_NAME,
        nom_unique,
        fichier_stream,
        length=len(fichier_contenu),
        content_type=type_mime
    )
    
    print(f"✅ Fichier uploadé: {nom_unique}")
    return nom_unique

def generer_lien_telechargement(nom_fichier: str, duree_heures: int = 24) -> str:
    """
    Génère un lien temporaire sécurisé pour télécharger un fichier.
    """
    from datetime import timedelta
    
    url = minio_client.presigned_get_object(
        BUCKET_NAME,
        nom_fichier,
        expires=timedelta(hours=duree_heures)
    )
    return url

def supprimer_fichier(nom_fichier: str):
    """Supprime un fichier de MinIO"""
    try:
        minio_client.remove_object(BUCKET_NAME, nom_fichier)
        print(f"✅ Fichier supprimé: {nom_fichier}")
    except S3Error as e:
        print(f"❌ Erreur lors de la suppression: {e}")
        raise