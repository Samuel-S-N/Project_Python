import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "snare-dev-secret-key")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(BASE_DIR, 'snare.db')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SEND_FILE_MAX_AGE_DEFAULT = 0  # Desabilita cache de arquivos estáticos em desenvolvimento
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB máximo total para uploads (permite múltiplas imagens de 5MB)

