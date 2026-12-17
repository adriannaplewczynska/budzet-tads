import logging
from flask import Flask
from .konfiguracja import TRYBY_KONFIGURACJI
from .rozszerzenia import baza_danych, menedzer_logowania, migracje


def create_app(tryb_uruchomienia="rozwojowa"):
    aplikacja = Flask(__name__)
    aplikacja.config.from_object(TRYBY_KONFIGURACJI[tryb_uruchomienia])
    if not aplikacja.config["SECRET_KEY"]:
        raise RuntimeError("Brak zmiennej SECRET_KEY")
    aplikacja.json.ensure_ascii = False
    aplikacja.logger.setLevel(logging.INFO)

    baza_danych.init_app(aplikacja)
    migracje.init_app(aplikacja, baza_danych, render_as_batch=True)
    menedzer_logowania.init_app(aplikacja)

    from . import modele

    @aplikacja.get("/")
    def strona_startowa():
        return "Budżet domowy - aplikacja działa!"

    return aplikacja