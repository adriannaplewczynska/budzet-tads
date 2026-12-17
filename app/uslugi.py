from datetime import date
from decimal import Decimal
from sqlalchemy import case, func
from sqlalchemy.exc import IntegrityError
from .modele import BudzetMiesieczny, Transakcja
from .rozszerzenia import baza_danych


def ogranicz_do_wlasciciela(zapytanie, model, uzytkownik):
    if uzytkownik.ma_role("administrator"):
        return zapytanie
    return zapytanie.where(model.autor_id == uzytkownik.id)


def zawez_transakcje(zapytanie, uzytkownik, kategoria=None, rok=None):
    zapytanie = ogranicz_do_wlasciciela(zapytanie, Transakcja, uzytkownik)
    if kategoria:
        zapytanie = zapytanie.where(Transakcja.kategoria == kategoria)
    if rok:
        zapytanie = zapytanie.where(
            Transakcja.data >= date(rok, 1, 1),
            Transakcja.data < date(rok + 1, 1, 1),
        )
    return zapytanie


def suma_typu(typ):
    return func.coalesce(func.sum(case((Transakcja.typ == typ, Transakcja.kwota), else_=0)), 0)


def zbuduj_podsumowanie(kategoria, liczba, przychody, wydatki):
    przychody = Decimal(przychody)
    wydatki = Decimal(wydatki)
    udzial = (wydatki / przychody).quantize(Decimal("0.0001")) if przychody > 0 else Decimal("0.0000")
    return {
        "kategoria": kategoria,
        "liczba_transakcji": liczba,
        "przychody": przychody,
        "wydatki": wydatki,
        "bilans": przychody - wydatki,
        "udzial_wydatkow": udzial,
    }


def dostepne_kategorie(uzytkownik):
    zapytanie = baza_danych.select(Transakcja.kategoria).distinct().order_by(Transakcja.kategoria)
    zapytanie = ogranicz_do_wlasciciela(zapytanie, Transakcja, uzytkownik)
    return list(baza_danych.session.scalars(zapytanie).all())


def policz_bilans(uzytkownik, kategoria=None, rok=None):
    zapytanie = baza_danych.select(func.count(Transakcja.id), suma_typu("przychod"), suma_typu("wydatek"))
    zapytanie = zawez_transakcje(zapytanie, uzytkownik, kategoria, rok)
    liczba, przychody, wydatki = baza_danych.session.execute(zapytanie).one()
    return zbuduj_podsumowanie(kategoria or "wszystkie", liczba, przychody, wydatki)


def zestawienie_kategorii(uzytkownik):
    zapytanie = (
        baza_danych.select(
            Transakcja.kategoria,
            func.count(Transakcja.id),
            suma_typu("przychod"),
            suma_typu("wydatek"),
        )
        .group_by(Transakcja.kategoria)
        .order_by(Transakcja.kategoria)
    )
    zapytanie = ogranicz_do_wlasciciela(zapytanie, Transakcja, uzytkownik)
    return [zbuduj_podsumowanie(*wiersz) for wiersz in baza_danych.session.execute(zapytanie).all()]


def dodaj_transakcje(uzytkownik, data_transakcji, typ, kategoria, kwota):
    transakcja = Transakcja(
        data=data_transakcji,
        typ=typ,
        kategoria=kategoria,
        kwota=Decimal(str(kwota)),
        autor_id=uzytkownik.id,
    )
    baza_danych.session.add(transakcja)
    baza_danych.session.commit()
    return transakcja


def znajdz_transakcje(id_transakcji, uzytkownik):
    zapytanie = baza_danych.select(Transakcja).where(Transakcja.id == id_transakcji)
    return baza_danych.session.scalar(ogranicz_do_wlasciciela(zapytanie, Transakcja, uzytkownik))


def szukaj_transakcji(uzytkownik, kategoria=None, rok=None, sortuj="-data", strona=1, na_strone=10):
    kolumny = {
        "id": Transakcja.id,
        "data": Transakcja.data,
        "kategoria": Transakcja.kategoria,
        "kwota": Transakcja.kwota,
    }
    kolumna = kolumny[sortuj.lstrip("-")]
    kolejnosc = kolumna.desc() if sortuj.startswith("-") else kolumna.asc()

    zapytanie_liczace = baza_danych.select(func.count(Transakcja.id))
    razem = baza_danych.session.scalar(zawez_transakcje(zapytanie_liczace, uzytkownik, kategoria, rok))

    zapytanie = (
        zawez_transakcje(baza_danych.select(Transakcja), uzytkownik, kategoria, rok)
        .order_by(kolejnosc, Transakcja.id)
        .limit(na_strone)
        .offset((strona - 1) * na_strone)
    )
    return baza_danych.session.scalars(zapytanie).all(), razem


def zapisz_budzet(uzytkownik, rok, miesiac, kategoria, limit_kwoty, uwagi=""):
    budzet = BudzetMiesieczny(
        rok=rok,
        miesiac=miesiac,
        kategoria=kategoria,
        limit_kwoty=Decimal(str(limit_kwoty)),
        uwagi=uwagi,
        autor_id=uzytkownik.id,
    )
    baza_danych.session.add(budzet)
    try:
        baza_danych.session.commit()
    except IntegrityError:
        baza_danych.session.rollback()
        return None
    return budzet


def wykaz_budzetow(uzytkownik):
    zapytanie = baza_danych.select(BudzetMiesieczny).order_by(
        BudzetMiesieczny.rok.desc(),
        BudzetMiesieczny.miesiac.desc(),
        BudzetMiesieczny.kategoria,
    )
    zapytanie = ogranicz_do_wlasciciela(zapytanie, BudzetMiesieczny, uzytkownik)
    return list(baza_danych.session.scalars(zapytanie).all())


def znajdz_budzet(id_budzetu, uzytkownik):
    zapytanie = baza_danych.select(BudzetMiesieczny).where(BudzetMiesieczny.id == id_budzetu)
    return baza_danych.session.scalar(ogranicz_do_wlasciciela(zapytanie, BudzetMiesieczny, uzytkownik))