from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


class BazaModeli(DeclarativeBase):
    pass


baza_danych = SQLAlchemy(model_class=BazaModeli)
migracje = Migrate()
menedzer_logowania = LoginManager()
menedzer_logowania.login_view = "autoryzacja.logowanie"
menedzer_logowania.login_message = "Zaloguj się, aby zobaczyć tę stronę"
menedzer_logowania.login_message_category = "warning"
menedzer_logowania.session_protection = "strong"