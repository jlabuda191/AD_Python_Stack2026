"""Wspólne ustawienia notatników projektu: ścieżki, odczyt danych i styl wykresów.

Każdy notatnik importuje ten moduł, dzięki czemu dane są wczytywane w jeden sposób:
- znacznikiem braku są tylko puste pole i ``NA`` (tak zapisuje eksport ankiety),
- napisy takie jak ``None`` czy ``Not applicable`` pozostają odpowiedziami,
- pola zawierające same białe znaki traktujemy jak brak,
- surowych plików nie nadpisujemy.
"""
from html import unescape
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def _znajdz_root():
    for path in (Path.cwd(), *Path.cwd().parents):
        if (path / "requirements.txt").is_file() and (path / "notebooks").is_dir():
            return path
    raise RuntimeError("Uruchom notatnik z katalogu repozytorium lub z notebooks/.")


ROOT = _znajdz_root()
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
PLIK_ODPOWIEDZI = RAW / "survey_results_public.csv"
PLIK_SCHEMATU = RAW / "survey_results_schema.csv"
NA_VALUES = ["", "NA"]

MIN_N = 100  # grupy mniejsze oznaczamy albo zasłaniamy

# Jedna paleta dla całego projektu (zgodna z notatnikiem 08)
KOLOR = "#2166ac"          # główny kolor słupków
KOLOR_2 = "#b2182b"        # drugi kolor do porównań
KOLOR_BRAK = "#d9d9d9"     # brak odpowiedzi / tło
CMAP_SEQ = "Blues"         # mapy ciepła z wartościami 0–100%
CMAP_DIV = "RdBu"          # mapy ciepła od -1 do 1 (korelacje)


def ustaw_styl():
    """Jeden styl wykresów we wszystkich notatnikach."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update({
        "figure.figsize": (10, 5),
        "figure.dpi": 100,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def wczytaj_ankiete(usecols=None):
    """Odpowiedzi ankiety ze wspólnymi znacznikami braków."""
    with PLIK_ODPOWIEDZI.open("rb") as plik:
        if plik.readline(256).startswith(b"version https://git-lfs.github.com/spec/"):
            raise RuntimeError("W data/raw/ jest wskaźnik Git LFS. Pobierz dane: git lfs pull.")
    df = pd.read_csv(PLIK_ODPOWIEDZI, usecols=usecols, low_memory=False,
                     keep_default_na=False, na_values=NA_VALUES)
    for col in df.select_dtypes(include=["object", "string"]).columns:
        puste = df[col].astype("string").str.fullmatch(r"\s*", na=False)
        if puste.any():
            df.loc[puste, col] = pd.NA
    return df


def wczytaj_schemat():
    """Słownik zmiennych ankiety (treść pytań, typy, liczniki odpowiedzi)."""
    return pd.read_csv(PLIK_SCHEMATU, keep_default_na=False, na_values=NA_VALUES)


def tresc_pytania(schemat, kolumna):
    """Treść pytania ze słownika; dla macierzy z dopiskiem podpunktu."""
    wiersz = schemat.loc[schemat["column"].eq(kolumna)]
    if wiersz.empty:
        return kolumna
    wiersz = wiersz.iloc[0]
    tekst = unescape(str(wiersz["question"]))
    if pd.notna(wiersz["sub"]):
        tekst += f" [{wiersz['sub']}]"
    return tekst
