"""TDD tests for loan installment calculator core logic."""
import pytest
from calculator import (
    annuity_schedule,
    decreasing_schedule,
    GraceType,
    ScheduleRow,
)


PRINCIPAL = 100_000.0
ANNUAL_RATE = 0.06
MONTHS = 12


# ── helpers ───────────────────────────────────────────────────────────────────

def total_interest(schedule: list[ScheduleRow]) -> float:
    return round(sum(r.interest for r in schedule), 2)


def total_capital(schedule: list[ScheduleRow]) -> float:
    return round(sum(r.capital for r in schedule), 2)


def all_positive(schedule: list[ScheduleRow]) -> bool:
    return all(r.payment >= 0 for r in schedule)


# ── annuity – no grace period ─────────────────────────────────────────────────

class TestAnnuityNoGrace:
    def setup_method(self):
        self.sched = annuity_schedule(PRINCIPAL, ANNUAL_RATE, MONTHS, 0, GraceType.NONE)

    def test_length(self):
        assert len(self.sched) == MONTHS

    def test_total_capital_repaid(self):
        assert abs(total_capital(self.sched) - PRINCIPAL) < 0.05

    def test_constant_payment(self):
        # All payments except the last (which absorbs rounding drift) must be equal
        payments = [r.payment for r in self.sched[:-1]]
        assert max(payments) - min(payments) < 0.02

    def test_interest_decreases(self):
        interests = [r.interest for r in self.sched]
        assert interests == sorted(interests, reverse=True)

    def test_all_payments_positive(self):
        assert all_positive(self.sched)

    def test_balance_reaches_zero(self):
        assert abs(self.sched[-1].balance) < 0.05

    def test_row_fields(self):
        r = self.sched[0]
        assert r.month == 1
        assert r.payment == pytest.approx(r.capital + r.interest, abs=0.01)


# ── decreasing – no grace period ──────────────────────────────────────────────

class TestDecreasingNoGrace:
    def setup_method(self):
        self.sched = decreasing_schedule(PRINCIPAL, ANNUAL_RATE, MONTHS, 0, GraceType.NONE)

    def test_length(self):
        assert len(self.sched) == MONTHS

    def test_total_capital_repaid(self):
        assert abs(total_capital(self.sched) - PRINCIPAL) < 0.05

    def test_constant_capital_portion(self):
        # All except last row (last absorbs rounding drift)
        capitals = [r.capital for r in self.sched[:-1]]
        expected = PRINCIPAL / MONTHS
        assert all(abs(c - expected) < 0.01 for c in capitals)

    def test_payment_decreases(self):
        payments = [r.payment for r in self.sched]
        assert payments == sorted(payments, reverse=True)

    def test_balance_reaches_zero(self):
        assert abs(self.sched[-1].balance) < 0.05


# ── annuity – interest-only grace ─────────────────────────────────────────────

class TestAnnuityInterestGrace:
    GRACE = 3

    def setup_method(self):
        self.sched = annuity_schedule(
            PRINCIPAL, ANNUAL_RATE, MONTHS, self.GRACE, GraceType.INTEREST_ONLY
        )

    def test_total_length(self):
        assert len(self.sched) == MONTHS + self.GRACE

    def test_grace_period_no_capital(self):
        grace_rows = self.sched[: self.GRACE]
        assert all(r.capital == 0.0 for r in grace_rows)

    def test_grace_payment_equals_interest_only(self):
        monthly_rate = ANNUAL_RATE / 12
        expected = round(PRINCIPAL * monthly_rate, 2)
        for r in self.sched[: self.GRACE]:
            assert abs(r.payment - expected) < 0.01

    def test_post_grace_constant_payment(self):
        post = self.sched[self.GRACE : -1]  # exclude last (rounding correction)
        payments = [r.payment for r in post]
        assert max(payments) - min(payments) < 0.02

    def test_total_capital_repaid(self):
        assert abs(total_capital(self.sched) - PRINCIPAL) < 0.05

    def test_balance_reaches_zero(self):
        assert abs(self.sched[-1].balance) < 0.05


# ── annuity – capitalization grace ────────────────────────────────────────────

class TestAnnuityCapitalizationGrace:
    GRACE = 3

    def setup_method(self):
        self.sched = annuity_schedule(
            PRINCIPAL, ANNUAL_RATE, MONTHS, self.GRACE, GraceType.CAPITALIZATION
        )

    def test_total_length(self):
        assert len(self.sched) == MONTHS + self.GRACE

    def test_grace_period_zero_payment(self):
        for r in self.sched[: self.GRACE]:
            assert r.payment == 0.0
            assert r.capital == 0.0

    def test_balance_grows_during_grace(self):
        # During capitalization grace balance grows each month
        balances = [r.balance for r in self.sched[: self.GRACE]]
        assert balances == sorted(balances)  # ascending: debt grows
        monthly_rate = ANNUAL_RATE / 12
        expected = PRINCIPAL * (1 + monthly_rate) ** self.GRACE
        assert abs(self.sched[self.GRACE - 1].balance - expected) < 0.10

    def test_total_capital_repaid_matches_capitalized_principal(self):
        monthly_rate = ANNUAL_RATE / 12
        capitalized = PRINCIPAL * (1 + monthly_rate) ** self.GRACE
        repaid = total_capital(self.sched)
        assert abs(repaid - capitalized) < 0.10


# ── decreasing – interest-only grace ─────────────────────────────────────────

class TestDecreasingInterestGrace:
    GRACE = 3

    def setup_method(self):
        self.sched = decreasing_schedule(
            PRINCIPAL, ANNUAL_RATE, MONTHS, self.GRACE, GraceType.INTEREST_ONLY
        )

    def test_total_length(self):
        assert len(self.sched) == MONTHS + self.GRACE

    def test_grace_period_no_capital(self):
        for r in self.sched[: self.GRACE]:
            assert r.capital == 0.0

    def test_post_grace_constant_capital(self):
        post = self.sched[self.GRACE : -1]  # exclude last (rounding correction)
        capitals = [r.capital for r in post]
        expected = PRINCIPAL / MONTHS
        assert all(abs(c - expected) < 0.01 for c in capitals)

    def test_total_capital_repaid(self):
        assert abs(total_capital(self.sched) - PRINCIPAL) < 0.05


# ── decreasing – capitalization grace ────────────────────────────────────────

class TestDecreasingCapitalizationGrace:
    GRACE = 3

    def setup_method(self):
        self.sched = decreasing_schedule(
            PRINCIPAL, ANNUAL_RATE, MONTHS, self.GRACE, GraceType.CAPITALIZATION
        )

    def test_total_length(self):
        assert len(self.sched) == MONTHS + self.GRACE

    def test_grace_period_zero_payment(self):
        for r in self.sched[: self.GRACE]:
            assert r.payment == 0.0

    def test_total_capital_repaid_matches_capitalized(self):
        monthly_rate = ANNUAL_RATE / 12
        capitalized = PRINCIPAL * (1 + monthly_rate) ** self.GRACE
        repaid = total_capital(self.sched)
        assert abs(repaid - capitalized) < 0.10


# ── edge cases ────────────────────────────────────────────────────────────────

class TestEdgeCases:
    def test_zero_grace(self):
        s = annuity_schedule(50_000, 0.05, 24, 0, GraceType.NONE)
        assert len(s) == 24

    def test_zero_interest_rate(self):
        s = annuity_schedule(12_000, 0.0, 12, 0, GraceType.NONE)
        assert abs(total_capital(s) - 12_000) < 0.05
        assert all(r.interest == 0.0 for r in s)

    def test_single_month(self):
        s = annuity_schedule(1_000, 0.12, 1, 0, GraceType.NONE)
        assert len(s) == 1
        assert abs(s[0].capital - 1_000) < 0.05

    def test_grace_equals_total(self):
        """Grace period == repayment months: schedule is all grace rows + normal rows."""
        s = annuity_schedule(10_000, 0.06, 6, 6, GraceType.INTEREST_ONLY)
        assert len(s) == 12

    def test_invalid_rate_raises(self):
        with pytest.raises(ValueError):
            annuity_schedule(10_000, -0.01, 12, 0, GraceType.NONE)

    def test_invalid_months_raises(self):
        with pytest.raises(ValueError):
            decreasing_schedule(10_000, 0.05, 0, 0, GraceType.NONE)
