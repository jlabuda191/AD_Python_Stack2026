# Jak respondenci Stack Overflow używają AI w pracy i czy mu ufają

Projekt zespołowy z przedmiotu *Analiza i wizualizacja danych w Pythonie* (Politechnika Gdańska, WZiE). Eksploracyjna analiza danych z ankiety **Stack Overflow Developer Survey 2026** (30 903 ważne odpowiedzi ze 169 krajów).

## Problem i pytania badawcze

Raporty z ankiet zwykle podają jeden odsetek „używa AI”. Sprawdzamy, *jak* z AI się korzysta i czy odpowiedzi różnią się między grupami respondentów:

| | Pytanie |
|---|---|
| **P1** | Czy częstotliwość używania AI różni się według stażu pracy? |
| **P2** | Do jakich zadań respondenci używają AI i jak zależy to od roli? |
| **P3** | Czy zaufanie do AI wiąże się z częstotliwością użycia, wiekiem i stażem? |
| **P4** | Przy których zadaniach AI jest oceniane jako użyteczne, a przy których rośnie satysfakcja? |

## Najważniejsze wyniki

- **P1:** staż nie różnicuje częstotliwości używania AI (ρ Spearmana od −0,01 do 0,03). Różnią się narzędzia: asystentów kodowania codziennie używa około trzech czwartych ich użytkowników, narzędzi wewnętrznych firm około połowy.
- **P2:** we wszystkich rolach AI służy głównie do pisania kodu w znanym obszarze (75%), debugowania (69%) i prostych pytań technicznych (63%). Role różnią się szerokością zastosowań, najbardziej przy testach (37–77%) i przeglądzie kodu (23–56%).
- **P3:** zaufanie rośnie z częstotliwością (ρ 0,13–0,23; wśród codziennych użytkowników asystentów kodowania szeroko ufa AI 32%, wśród rzadkich 9%), a prawie nie zależy od wieku i stażu (ρ 0,07 i 0,06). Najczęstsza postawa to zaufanie warunkowe: „ufam, gdy mogę zweryfikować wynik”.
- **P4:** u tej samej osoby użyteczność i wzrost satysfakcji idą w parze (ρ 0,56–0,75). AI najczęściej pomaga przy implementacji (75% ocen „przydatne”) i debugowaniu (73%), najrzadziej przy komunikacji (35%). Implementacja ma jednocześnie najwięcej deklaracji spadku satysfakcji (20%).

Wyniki opisują respondentów ankiety (ochotnicza próba rekrutowana przez kanały Stack Overflow), a nie wszystkich programistów, i pokazują współwystępowanie, nie przyczyny.

## Raport końcowy

Całą pracę w skrócie (wstęp, czyszczenie, wizualizacje, analiza opisowa, wnioski) zawiera [`notebooks/00_raport_koncowy.ipynb`](notebooks/00_raport_koncowy.ipynb). Notatnik działa samodzielnie od surowych danych (Run All, ok. 1 minuty), a jego wersja do czytania to [`docs/index.html`](docs/index.html): spis treści z boku, kod zwinięty pod przyciskami „Kod”, wykresy powiększane kliknięciem.

Po zmianach w raporcie HTML odświeżamy jednym poleceniem z katalogu repozytorium:

```bash
python raport/zbuduj_html.py --wykonaj   # uruchamia notatnik od zera i zapisuje docs/index.html
```

Znaczniki komórek (Jupyter Lab: panel Property Inspector; VS Code: polecenie „Add Cell Tag”) sterują wyglądem: `show` pokazuje kod od razu, `setup` zwija komórkę techniczną, `tab:<nazwa>` składa kolejne komórki w zakładki. Szablon strony to `raport/szablon.html`.

## Notatniki (czytać po kolei)

| Notatnik | Część pracy | Zawartość |
|---|---|---|
| [00](notebooks/00_raport_koncowy.ipynb) | Raport końcowy | cała praca w skrócie; źródło `docs/index.html` |
| [01](notebooks/01_analiza_2026.ipynb) | Wstęp | zbiór, źródło, pytania badawcze, zmienne |
| [02](notebooks/02_walidacja_i_pierwsza_analiza.ipynb) | Czyszczenie | walidacja ze słownikiem, duplikaty, zakresy `WorkExp`, profil respondentów |
| [03](notebooks/03_analiza_brakow_2026.ipynb) | Czyszczenie | struktura braków, pytania warunkowe, mechanizmy MCAR/MAR/MNAR |
| [04](notebooks/04_zaleznosci_ankieta_2026.ipynb) | Analiza opisowa | rekonesans: współwybór narzędzi, czas użycia a zaufanie |
| [05](notebooks/05_pytania_badawcze_analiza_brakow.ipynb) | Czyszczenie | braki w zmiennych P1–P4 i zasady doboru prób |
| [06](notebooks/06_imputacja_workexp_wersja_poprawiona.ipynb) | Aneks | imputacja `WorkExp` (hot-deck) jako analiza wrażliwości |
| [07](notebooks/07_czyszczenie_i_przygotowanie_danych.ipynb) | Czyszczenie | kodowanie zmiennych, próby P1–P4, eksport do `data/processed/` |
| [08](notebooks/08_wizualizacje_roboczo.ipynb) | Wizualizacje, analiza, wnioski | odpowiedzi na P1–P4 |

`notebooks/wspolne.py` zawiera wspólny odczyt danych (brakiem jest tylko puste pole lub `NA`) i styl wykresów.

## Uruchomienie

Wymagany Python 3.11+ i [Git LFS](https://git-lfs.com) (plik z odpowiedziami ma ok. 120 MB).

```bash
git clone https://github.com/jlabuda191/AD_Python_Stack2026.git
cd AD_Python_Stack2026
git lfs pull                      # pobiera data/raw/survey_results_public.csv
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Notatniki otwieramy w Jupyterze lub VS Code i uruchamiamy po kolei (Run All). Notatnik 08 czyta pliki zapisane przez 07 w `data/processed/` (katalog poza gitem). Wszystkie notatniki naraz:

```bash
for f in notebooks/0*.ipynb; do jupyter nbconvert --to notebook --execute --inplace "$f"; done
```

## Dane i licencja

Źródło: [Stack Overflow Developer Survey 2026](https://survey.stackoverflow.co/2026), dane zbierane 23.06–5.08.2026 ([metodologia](https://survey.stackoverflow.co/2026/methodology)). Baza na licencji Open Database License 1.0, zawartość na licencji Database Contents License 1.0. Surowych plików w `data/raw/` nie modyfikujemy.
