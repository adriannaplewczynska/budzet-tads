from datetime import date, datetime
from decimal import Decimal
from flask_login import UserMixin
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint, false, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash
from .rozszerzenia import baza_danych


class Uzytkownik(baza_danych.Model, UserMixin):
    __tablename__ = "uzytkownik"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    login: Mapped[str] = mapped_column(String(60), nullable=False, unique=True)
    skrot_hasla: Mapped[str] = mapped_column(String(255), nullable=False)
    rola: Mapped[str] = mapped_column(String(20), nullable=False, default="analityk")
    aktywne: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    budzety: Mapped[list["BudzetMiesieczny"]] = relationship(back_populates="autor")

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
        UniqueConstraint("rok", "kategoria", name="uq_budzet_rok_kategoria"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rok: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    kategoria: Mapped[str] = mapped_column(String(20), nullable=False)
    limit_kwoty: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    utworzono: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    uwagi: Mapped[str | None] = mapped_column(String(200), nullable=True)
    szczegoly: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=false())
    autor_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("uzytkownik.id", name="fk_budzet_autor_id_uzytkownik"),
        nullable=True,
    )

    autor: Mapped[Uzytkownik | None] = relationship(back_populates="budzety")
    wydatki: Mapped[list["Wydatek"]] = relationship(back_populates="budzet")


class Wydatek(baza_danych.Model):
    __tablename__ = "wydatek"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    data: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    kategoria: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    przychod: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    koszt: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    budzet_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("budzet_miesieczny.id", name="fk_wydatek_budzet_id_budzet_miesieczny"),
        nullable=True,
    )

    budzet: Mapped[BudzetMiesieczny | None] = relationship(back_populates="wydatki")