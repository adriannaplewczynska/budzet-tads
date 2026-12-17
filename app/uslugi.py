from datetime import date
from decimal import Decimal
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from .modele import BudzetMiesieczny, Wydatek
from .rozszerzenia import baza_danych


def zawez_zapytanie(zapytanie, kategoria=None, rok=None):
    if kategoria:
        zapytanie = zapytanie.where(Wydatek.kategoria == kategoria)
    if rok:
        zapytanie = zapytanie.where(
            Wydatek.data >= date(rok, 1, 1),
            Wydatek.data < date(rok + 1, 1, 1),
        )
    return zapytanie


def dostepne_kategorie():
    zapytanie = baza_danych.select(Wydatek.kategoria).distinct().order_by(Wydatek.kategoria)
    return list(baza_danych.session.scalars(zapytanie).all())


def policz_bilans(kategoria=None, rok=None):
    zapytanie = zawez_zapytanie(
        baza_danych.select(
            func.count().label("liczba_wydatkow"),
            func.coalesce(func.sum(Wydatek.przychod), 0).label("przychod"),
            func.coalesce(func.sum(Wydatek.koszt), 0).label("koszt"),
        ),
        kategoria,
        rok,
    )
    wiersz = baza_danych.session.execute(zapytanie).one()
    przychod = Decimal(wiersz.przychod)
    koszt = Decimal(wiersz.koszt)
    bilans = przychod - koszt
    udzial_kosztow = (koszt / przychod).quantize(Decimal("0.0001")) if przychod > 0 else Decimal("0.0000")
    return {
        "kategoria": kategoria or "wszystkie",
        "liczba_wydatkow": wiersz.liczba_wydatkow,
        "przychod": przychod,
        "koszt": koszt,
        "bilans": bilans,
        "udzial_kosztow": udzial_kosztow,
    }


def zestawienie_kategorii():
    zapytanie = (
        baza_danych.select(
            Wydatek.kategoria,
            func.count().label("liczba_wydatkow"),
            func.coalesce(func.sum(Wydatek.przychod), 0).label("przychod"),
            func.coalesce(func.sum(Wydatek.koszt), 0).label("koszt"),
        )
        .group_by(Wydatek.kategoria)
        .order_by(Wydatek.kategoria)
    )
    wynik = []
    for wiersz in baza_danych.session.execute(zapytanie).all():
        przychod = Decimal(wiersz.przychod)
        koszt = Decimal(wiersz.koszt)
        bilans = przychod - koszt
        udzial_kosztow = (koszt / przychod).quantize(Decimal("0.0001")) if przychod > 0 else Decimal("0.0000")
        wynik.append(
            {
                "kategoria": wiersz.kategoria,
                "liczba_wydatkow": wiersz.liczba_wydatkow,
                "przychod": przychod,
                "koszt": koszt,
                "bilans": bilans,
                "udzial_kosztow": udzial_kosztow,
            }
        )
    return wynik


def dodaj_wydatek(data_wydatku, kategoria, przychod, koszt):
    wydatek = Wydatek(
        data=data_wydatku,
        kategoria=kategoria,
        przychod=Decimal(str(przychod)),
        koszt=Decimal(str(koszt)),
    )
    baza_danych.session.add(wydatek)
    baza_danych.session.commit()
    return wydatek


def znajdz_wydatek(id_wydatku):
    return baza_danych.session.get(Wydatek, id_wydatku)


def szukaj_wydatkow(kategoria=None, rok=None, sortuj="-data", strona=1, na_strone=10):
    kolumny = {
        "id": Wydatek.id,
        "data": Wydatek.data,
        "kategoria": Wydatek.kategoria,
        "przychod": Wydatek.przychod,
        "koszt": Wydatek.koszt,
    }
    kolumna = kolumny[sortuj.lstrip("-")]
    kolejnosc = kolumna.desc() if sortuj.startswith("-") else kolumna.asc()

    zapytanie_liczace = zawez_zapytanie(baza_danych.select(func.count()).select_from(Wydatek), kategoria, rok)
    razem = baza_danych.session.scalar(zapytanie_liczace)

    zapytanie = (
        zawez_zapytanie(baza_danych.select(Wydatek), kategoria, rok)
        .order_by(kolejnosc, Wydatek.id)
        .limit(na_strone)
        .offset((strona - 1) * na_strone)
    )
    return baza_danych.session.scalars(zapytanie).all(), razem


def zapisz_budzet(rok, kategoria, limit_kwoty, uwagi="", szczegoly=False, autor_id=None):
    budzet = BudzetMiesieczny(
        rok=rok,
        kategoria=kategoria,
        limit_kwoty=Decimal(str(limit_kwoty)),
        uwagi=uwagi,
        szczegoly=szczegoly,
        autor_id=autor_id,
    )
    baza_danych.session.add(budzet)
    try:
        baza_danych.session.commit()
    except IntegrityError:
        baza_danych.session.rollback()
        return None
    return budzet


def wykaz_budzetow():
    zapytanie = baza_danych.select(BudzetMiesieczny).order_by(
        BudzetMiesieczny.rok.desc(),
        BudzetMiesieczny.kategoria.asc(),
    )
    return list(baza_danych.session.scalars(zapytanie).all())


def budzety_roku(rok):
    zapytanie = (
        baza_danych.select(BudzetMiesieczny)
        .where(BudzetMiesieczny.rok == rok)
        .order_by(BudzetMiesieczny.kategoria.asc())
    )
    return list(baza_danych.session.scalars(zapytanie).all())


def budzet_dostepny(id_budzetu, uzytkownik):
    zapytanie = baza_danych.select(BudzetMiesieczny).where(BudzetMiesieczny.id == id_budzetu)
    if not uzytkownik.ma_role("kierownik"):
        zapytanie = zapytanie.where(BudzetMiesieczny.autor_id == uzytkownik.id)
    return baza_danych.session.scalar(zapytanie)