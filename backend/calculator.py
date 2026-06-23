"""Core loan installment calculator — annuity and decreasing with grace period."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import NamedTuple


class GraceType(str, Enum):
    NONE = "none"
    INTEREST_ONLY = "interest_only"
    CAPITALIZATION = "capitalization"


class ScheduleRow(NamedTuple):
    month: int
    payment: float
    capital: float
    interest: float
    balance: float  # remaining balance AFTER payment


def _validate(principal: float, annual_rate: float, months: int) -> None:
    if annual_rate < 0:
        raise ValueError("annual_rate must be >= 0")
    if months < 1:
        raise ValueError("months must be >= 1")
    if principal <= 0:
        raise ValueError("principal must be > 0")


def _r(annual_rate: float) -> float:
    return annual_rate / 12


def _annuity_pmt(principal: float, monthly_rate: float, n: int) -> float:
    """Standard annuity payment formula."""
    if monthly_rate == 0:
        return round(principal / n, 2)
    return principal * monthly_rate * (1 + monthly_rate) ** n / ((1 + monthly_rate) ** n - 1)


def annuity_schedule(
    principal: float,
    annual_rate: float,
    months: int,
    grace_months: int,
    grace_type: GraceType,
) -> list[ScheduleRow]:
    """Return full annuity (equal payment) schedule including grace period."""
    _validate(principal, annual_rate, months)
    r = _r(annual_rate)
    rows: list[ScheduleRow] = []
    balance = principal
    month = 0

    # ── grace period ──────────────────────────────────────────────────────────
    for _ in range(grace_months):
        month += 1
        if grace_type == GraceType.CAPITALIZATION:
            interest = round(balance * r, 2)
            balance = round(balance + interest, 6)
            rows.append(ScheduleRow(month, 0.0, 0.0, interest, round(balance, 2)))
        else:  # INTEREST_ONLY
            interest = round(balance * r, 2)
            rows.append(ScheduleRow(month, interest, 0.0, interest, round(balance, 2)))

    # ── repayment period ──────────────────────────────────────────────────────
    pmt = _annuity_pmt(balance, r, months)

    for i in range(months):
        month += 1
        interest = round(balance * r, 2)
        capital = round(pmt - interest, 2)
        # last installment: adjust for rounding drift
        if i == months - 1:
            capital = round(balance, 2)
            pmt = capital + interest
        balance = round(balance - capital, 6)
        rows.append(ScheduleRow(month, round(pmt, 2), capital, interest, round(max(balance, 0), 2)))

    return rows


def decreasing_schedule(
    principal: float,
    annual_rate: float,
    months: int,
    grace_months: int,
    grace_type: GraceType,
) -> list[ScheduleRow]:
    """Return decreasing installment schedule including grace period."""
    _validate(principal, annual_rate, months)
    r = _r(annual_rate)
    rows: list[ScheduleRow] = []
    balance = principal
    month = 0

    # ── grace period ──────────────────────────────────────────────────────────
    for _ in range(grace_months):
        month += 1
        if grace_type == GraceType.CAPITALIZATION:
            interest = round(balance * r, 2)
            balance = round(balance + interest, 6)
            rows.append(ScheduleRow(month, 0.0, 0.0, interest, round(balance, 2)))
        else:  # INTEREST_ONLY
            interest = round(balance * r, 2)
            rows.append(ScheduleRow(month, interest, 0.0, interest, round(balance, 2)))

    # ── repayment period ──────────────────────────────────────────────────────
    capitalized_principal = round(balance, 2)
    fixed_capital = capitalized_principal / months

    for i in range(months):
        month += 1
        interest = round(balance * r, 2)
        # last installment: pay exact remaining balance
        capital = round(balance, 2) if i == months - 1 else round(fixed_capital, 2)
        payment = round(capital + interest, 2)
        balance = round(balance - capital, 6)
        rows.append(ScheduleRow(month, payment, capital, interest, round(max(balance, 0), 2)))

    return rows
