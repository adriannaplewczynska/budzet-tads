import os
from pathlib import Path

KATALOG_GLOWNY_PROJEKTU = Path(__file__).resolve().parent.parent


class KonfiguracjaBazowa:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///budzet.db")
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)
    SQLALCHEMY_ECHO = False
    WTF_I18N_ENABLED = False
    MAX_CONTENT_LENGTH = 1024 * 1024
    CZAS_WAZNOSCI_TOKENU_SEKUNDY = 3600
    DEBUG = False


class KonfiguracjaRozwojowa(KonfiguracjaBazowa):
    SECRET_KEY = KonfiguracjaBazowa.SECRET_KEY or "tymczasowy-klucz-lokalny"
    DEBUG = True


class KonfiguracjaTestowa(KonfiguracjaBazowa):
    SECRET_KEY = "klucz-testowy"
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


TRYBY_KONFIGURACJI = {
    "rozwojowa": KonfiguracjaRozwojowa,
    "produkcyjna": KonfiguracjaBazowa,
    "testowa": KonfiguracjaTestowa,
}