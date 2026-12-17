from datetime import date, datetime
from decimal import Decimal
from flask_login import UserMixin
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash
from .rozszerzenia import baza_danych


class Uzytkownik(baza_danych.Model, UserMixin):
    __tablename__ = "uzytkownik"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    login: Mapped[str] = mapped_column(String(60), nullable=False, unique=True)
    skrot_hasla: Mapped[str] = mapped_column(String(255), nullable=False)
    rola: Mapped[str] = mapped_column(String(20), nullable=False, default="domownik")
    aktywne: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    budzety: Mapped[list["BudzetMiesieczny"]] = relationship(back_populates="autor")
    transakcje: Mapped[list["Transakcja"]] = relationship(back_populates="autor")

    def ustaw_haslo(self, haslo):
        self.skrot_hasla = generate_password_hash(haslo)

    def sprawdz_haslo(self, haslo):
        return check_password_hash(self.skrot_hasla, haslo)

    @property
    def is_active(self):
        return self.aktywne

    def ma_role(self, *wymagane_role):
        return self.rola in wymagane_role


class BudzetMiesieczny(baza_danych.Model):
    __tablename__ = "budzet_miesieczny"
    __table_args__ = (
        UniqueConstraint("autor_id", "rok", "miesiac", "kategoria", name="uq_budzet_autor_okres_kategoria"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rok: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    miesiac: Mapped[int] = mapped_column(Integer, nullable=False)
    kategoria: Mapped[str] = mapped_column(String(20), nullable=False)
    limit_kwoty: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    uwagi: Mapped[str | None] = mapped_column(String(200), nullable=True)
    utworzono: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    autor_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("uzytkownik.id", name="fk_budzet_autor_id_uzytkownik"),
        nullable=False,
    )

    autor: Mapped[Uzytkownik] = relationship(back_populates="budzety")


class Transakcja(baza_danych.Model):
    __tablename__ = "transakcja"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    data: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    typ: Mapped[str] = mapped_column(String(10), nullable=False)
    kategoria: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    kwota: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    autor_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("uzytkownik.id", name="fk_transakcja_autor_id_uzytkownik"),
        nullable=False,
        index=True,
    )

    autor: Mapped[Uzytkownik] = relationship(back_populates="transakcje")