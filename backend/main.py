"""FastAPI loan calculator REST API."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, model_validator
from calculator import annuity_schedule, decreasing_schedule, GraceType, ScheduleRow

app = FastAPI(title="Loan Calculator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["POST"],
    allow_headers=["*"],
)


class ScheduleRequest(BaseModel):
    principal: float = Field(gt=0)
    annual_rate: float = Field(ge=0, le=1)
    months: int = Field(ge=1, le=600)
    grace_months: int = Field(ge=0, le=120, default=0)
    grace_type: GraceType = GraceType.NONE
    installment_type: str = Field(default="annuity", pattern="^(annuity|decreasing)$")

    @model_validator(mode="after")
    def grace_type_matches(self) -> "ScheduleRequest":
        if self.grace_months == 0 and self.grace_type != GraceType.NONE:
            self.grace_type = GraceType.NONE
        if self.grace_months > 0 and self.grace_type == GraceType.NONE:
            raise ValueError("grace_type must be set when grace_months > 0")
        return self


class ScheduleRowOut(BaseModel):
    month: int
    payment: float
    capital: float
    interest: float
    balance: float
    is_grace: bool


class ScheduleResponse(BaseModel):
    rows: list[ScheduleRowOut]
    total_payment: float
    total_interest: float
    total_capital: float


def _to_out(row: ScheduleRow, grace_months: int) -> ScheduleRowOut:
    return ScheduleRowOut(
        month=row.month,
        payment=row.payment,
        capital=row.capital,
        interest=row.interest,
        balance=row.balance,
        is_grace=row.month <= grace_months,
    )


@app.post("/schedule", response_model=ScheduleResponse)
def get_schedule(req: ScheduleRequest) -> ScheduleResponse:
    try:
        fn = annuity_schedule if req.installment_type == "annuity" else decreasing_schedule
        rows = fn(req.principal, req.annual_rate, req.months, req.grace_months, req.grace_type)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    out = [_to_out(r, req.grace_months) for r in rows]
    return ScheduleResponse(
        rows=out,
        total_payment=round(sum(r.payment for r in rows), 2),
        total_interest=round(sum(r.interest for r in rows), 2),
        total_capital=round(sum(r.capital for r in rows), 2),
    )
