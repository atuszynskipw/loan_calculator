# Kalkulator rat kredytu

Aplikacja do obliczania harmonogramów spłat kredytu z karencją. Backend w FastAPI, frontend w React. Rdzeń budowany metodą TDD — testy pisane przed implementacją.

---

## Funkcje

- **Raty równe (annuity)** — stała rata miesięczna przez cały okres spłaty
- **Raty malejące (decreasing)** — stała część kapitałowa, malejące odsetki
- **Karencja odsetkowa** — w okresie karencji płacisz tylko odsetki; kapitał spłacany po karencji
- **Karencja kapitalizacyjna** — brak płatności; odsetki doliczone do salda długu
- Panel z **suwakami** oprocentowania i długości karencji przeliczanymi w czasie rzeczywistym
- **Wykres** harmonogramu (słupkowy skumulowany + linia salda)
- **Tabela** rat z oznaczeniem wierszy karencji

---

## Struktura projektu

```
loan_calculator/
├── backend/
│   ├── calculator.py          # rdzeń logiki biznesowej
│   ├── main.py                # FastAPI REST API
│   ├── requirements.txt
│   └── tests/
│       ├── test_calculator.py # 35 testów jednostkowych
│       └── test_api.py        # 10 testów integracyjnych
└── frontend/
    ├── index.html
    ├── vite.config.js
    ├── package.json
    └── src/
        ├── App.jsx
        ├── index.css
        └── components/
            ├── LoanForm.jsx       # formularz z suwakami
            ├── ScheduleChart.jsx  # wykres Chart.js
            └── ScheduleTable.jsx  # tabela harmonogramu
```

---

## Uruchomienie

### Wymagania

- Python 3.10+
- Node.js 18+

### Backend

```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

API dostępne pod `http://localhost:8000`. Dokumentacja Swagger: `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Panel dostępny pod `http://localhost:5173`. Requesty do `/schedule` są automatycznie proxy'owane na port 8000.

### Testy

```bash
cd backend
python -m pytest tests/ -v
```

Wynik: **45 testów, 0 niepowodzeń**.

---

## API

### `POST /schedule`

**Request body:**

| Pole | Typ | Opis |
|---|---|---|
| `principal` | float | Kwota kredytu (PLN), > 0 |
| `annual_rate` | float | Oprocentowanie roczne, 0–1 (np. 0.075 = 7,5%) |
| `months` | int | Liczba miesięcy spłaty, 1–600 |
| `grace_months` | int | Liczba miesięcy karencji, 0–120 |
| `grace_type` | string | `none` / `interest_only` / `capitalization` |
| `installment_type` | string | `annuity` / `decreasing` |

**Response:**

```json
{
  "rows": [
    {
      "month": 1,
      "payment": 500.00,
      "capital": 0.00,
      "interest": 500.00,
      "balance": 100000.00,
      "is_grace": true
    }
  ],
  "total_payment": 125000.00,
  "total_capital": 100000.00,
  "total_interest": 25000.00
}
```

---

## Matematyka

### Rata równa (annuity)

```
r = annual_rate / 12
PMT = P × r × (1+r)^n / ((1+r)^n − 1)
```

### Karencja odsetkowa

W każdym miesiącu karencji: `payment = balance × r`, kapitał = 0. Po karencji PMT obliczane na oryginalnym saldzie.

### Karencja kapitalizacyjna

W każdym miesiącu karencji: `payment = 0`, `balance += balance × r`. Po karencji PMT obliczane na zaktualizowanym saldzie:

```
balance_po_karencji = P × (1 + r)^grace_months
```

### Rata malejąca

```
capital = P / n  (stała część)
interest = balance × r  (malejąca część)
payment = capital + interest
```

---

## Pokrycie testami

| Klasa testów | Testy | Opis |
|---|---|---|
| `TestAnnuityNoGrace` | 7 | Raty równe bez karencji |
| `TestDecreasingNoGrace` | 5 | Raty malejące bez karencji |
| `TestAnnuityInterestGrace` | 6 | Raty równe, karencja odsetkowa |
| `TestAnnuityCapitalizationGrace` | 4 | Raty równe, karencja kapitalizacyjna |
| `TestDecreasingInterestGrace` | 4 | Raty malejące, karencja odsetkowa |
| `TestDecreasingCapitalizationGrace` | 3 | Raty malejące, karencja kapitalizacyjna |
| `TestEdgeCases` | 6 | Przypadki brzegowe (0% stopa, 1 miesiąc, walidacja) |
| `TestScheduleEndpoint` | 10 | Testy integracyjne API |
| **Razem** | **45** | |
