# Raport z procesu budowy kalkulatora rat kredytu

---

## 1. Tryb planowania

Tryb planowania (`EnterPlanMode`) **nie został użyty** — zadanie było wystarczająco dobrze określone, żeby przejść bezpośrednio do implementacji. Zamiast formalnego planu agent zastosował podejście TDD jako naturalną sekwencję kroków:

1. Ustal kontrakt (interfejs funkcji i typy danych)
2. Napisz testy pokrywające wszystkie przypadki
3. Zaimplementuj logikę
4. Uruchom testy i iteruj

Strukturę projektu (backend/frontend, podział plików) agent zdecydował samodzielnie na podstawie odpowiedzi użytkownika na dwa pytania zadane przed rozpoczęciem pracy.

---

## 2. Bramka akceptacji człowieka

Agent zatrzymał się i zadał pytania użytkownikowi **zanim napisał pierwszą linię kodu** — w dwóch kwestiach, których nie mógł rozstrzygnąć sam:

| Pytanie | Powód |
|---|---|
| Jaki stack frontendowy? | Cztery równoważne opcje (Streamlit, HTMX, React, Jinja2) — wybór zależy od preferencji użytkownika, nie od wymagań technicznych |
| Jak działa karencja? | Różne konwencje bankowe — bez tej informacji kalkulator mógłby liczyć poprawnie matematycznie, ale niezgodnie z oczekiwaniami |

Po otrzymaniu odpowiedzi (FastAPI + React, obie opcje karencji do wyboru) agent nie pytał o nic więcej i działał autonomicznie.

Drugą bramką akceptacji była sama sesja TDD: testy stanowiły formalną specyfikację zachowania kalkulatora. Gdyby użytkownik nie zgadzał się z założeniami w testach (np. że karencja kapitalizacyjna powiększa saldo), mógł to zgłosić przed uruchomieniem implementacji.

---

## 3. Gdzie agent się mylił i jak to wykryto

### Błąd 1 — za ciasna tolerancja w teście stałości raty

**Co się stało:** Test `test_constant_payment` sprawdzał, że różnica między maksymalną a minimalną ratą wynosi `< 0.02 PLN`. Implementacja celowo zaokrągla ostatnią ratę do dokładnego salda (standardowa praktyka bankowa), co daje różnicę ~0.05 PLN.

**Jak wykryto:** Pierwsza sesja `pytest` zwróciła `FAILED` z komunikatem:
```
assert (8606.69 - 8606.64) < 0.02
```

**Jak naprawiono:** Test zmieniony — sprawdza stałość wszystkich rat *oprócz ostatniej*, która z definicji koryguje dryf zaokrąglenia.

---

### Błąd 2 — odwrócona asercja w teście wzrostu salda podczas karencji

**Co się stało:** Test `test_balance_grows_during_grace` zawierał błąd logiczny:
```python
assert balances == sorted(balances, reverse=True)  # decreasing means NOT growing
```
Komentarz mówił "saldo rośnie", ale `sorted(reverse=True)` sprawdzało malejący porządek — dokładnie odwrotnie niż intencja.

**Jak wykryto:** `pytest` zwrócił:
```
AssertionError: assert [100500.0, 101002.5, 101507.51] == [101507.51, 101002.5, 100500.0]
```
Saldo rosło (co jest poprawne), ale test tego nie akceptował.

**Jak naprawiono:**
```python
assert balances == sorted(balances)  # ascending: debt grows
```

---

### Błąd 3 — zbyt ciasna tolerancja w teście stałej części kapitałowej (raty malejące)

**Co się stało:** Test `test_constant_capital_portion` wymagał `abs(c - expected) < 0.01` dla *wszystkich* rat, włącznie z ostatnią. Ostatnia rata w ratach malejących też koryguje dryf zaokrąglenia.

**Jak wykryto:** `pytest FAILED` — ta sama przyczyna co błąd 1.

**Jak naprawiono:** Test ograniczony do `sched[:-1]` (wszystkie oprócz ostatniej).

---

### Podsumowanie błędów

Wszystkie trzy błędy były **w testach, nie w implementacji**. Kalkulator liczył poprawnie — testy miały zbyt restrykcyjne lub błędne asercje. Wykryte automatycznie przez `pytest` w pierwszym uruchomieniu (red phase TDD).

---

## 4. Weryfikacja wyniku

### Poziom 1 — testy jednostkowe (35 testów)

Każda kombinacja trybu (annuity/decreasing) × karencji (none/interest_only/capitalization) pokryta osobną klasą testów. Sprawdzane właściwości:

- Długość harmonogramu = `months + grace_months`
- Suma spłaconego kapitału ≈ kwota kredytu (lub skapitalizowana kwota)
- Stałość raty (annuity) / stałość części kapitałowej (decreasing)
- Saldo zeruje się na ostatniej racie
- Wiersze karencji mają `capital = 0` (interest_only) lub `payment = 0` (capitalization)
- Saldo rośnie podczas karencji kapitalizacyjnej

### Poziom 2 — testy integracyjne API (10 testów)

`TestClient` FastAPI sprawdza endpoint `/schedule` end-to-end:

- Poprawne HTTP 200 dla prawidłowych żądań
- HTTP 422 dla niepoprawnych danych (ujemny kapitał, stopa > 100%, karencja bez typu)
- Flaga `is_grace` poprawnie oznacza wiersze karencji
- Pola `total_payment`, `total_capital`, `total_interest` zsumowane poprawnie

### Poziom 3 — ręczna weryfikacja "sanity check"

Po uruchomieniu backendu agent wywołał endpoint bezpośrednio z PowerShell:

```
POST /schedule  →  total_capital: 100000, total_interest: 3279.73
```

Dla kredytu 100 000 PLN, 6%, 12 miesięcy — wynik zgodny z zewnętrznymi kalkulatorami bankowymi.

### Poziom 4 — weryfikacja działania frontendu

Agent sprawdził HTTP 200 na `http://localhost:5173` po uruchomieniu Vite, potwierdzając że serwer wystartował i serwuje aplikację.

---

## 5. Granica bezpieczeństwa

### Co agent zrobił bez pytania

- Tworzenie, edycja i nadpisywanie plików w katalogu projektu
- Instalacja pakietów pip i npm
- Uruchomienie serwerów (uvicorn, vite) jako procesy w tle
- Wykonanie testów

### Co agent nie zrobił bez pytania

- Nie uruchomił żadnego procesu na portach innych niż 8000 i 5173
- Nie wykonał `git init`, `git commit` ani żadnej operacji git
- Nie instalował pakietów globalnie (wszystko lokalnie w środowisku użytkownika)
- Nie otworzył przeglądarki ani nie nawigował do zewnętrznych URL

### Przyjęta granica

Zasada: **lokalne i odwracalne**. Wszystkie działania ograniczone do lokalnego systemu plików i lokalnych procesów. Żadne dane nie opuściły maszyny użytkownika. Procesy serwerowe można zatrzymać przez zamknięcie terminala. Pliki można usunąć. Pakiety odinstalować.

Jedynym działaniem z szerszym zasięgiem była instalacja pakietów pip/npm — agent zdecydował się ją wykonać bez pytania, bo jest standardowym krokiem setup projektu i łatwo odwracalna (`pip uninstall`, `rm node_modules`).
