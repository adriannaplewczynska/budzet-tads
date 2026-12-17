import logging
from flask import Flask
from .konfiguracja import TRYBY_KONFIGURACJI


def create_app(tryb_uruchomienia="rozwojowa"):
    aplikacja = Flask(__name__)
    aplikacja.config.from_object(TRYBY_KONFIGURACJI[tryb_uruchomienia])
    aplikacja.json.ensure_ascii = False
    aplikacja.logger.setLevel(logging.INFO)

    @aplikacja.get("/")
    def strona_startowa():
        return "Budżet domowy - aplikacja działa!"

    return aplikacja