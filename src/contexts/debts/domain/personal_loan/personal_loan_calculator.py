from dataclasses import dataclass
from decimal import Decimal


def _round2(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"))


@dataclass(frozen=True)
class AmortizationRow:
    month_number: int
    saldo_inicial: Decimal
    interes: Decimal
    abono_capital: Decimal
    cuota: Decimal
    saldo_final: Decimal


@dataclass(frozen=True)
class LoanCalculationResult:
    cuota: Decimal
    total_pagado: Decimal
    total_intereses: Decimal
    amortizacion: list[AmortizationRow]


class PersonalLoanCalculator:
    @staticmethod
    def calculate(capital: Decimal, cat_anual: Decimal, plazo_meses: int) -> LoanCalculationResult:
        r = cat_anual / Decimal("12")
        factor = (Decimal("1") + r) ** plazo_meses
        cuota = _round2(capital * (r * factor) / (factor - Decimal("1")))

        amortizacion: list[AmortizationRow] = []
        saldo = capital
        for mes in range(1, plazo_meses + 1):
            interes = _round2(saldo * r)
            abono_capital = _round2(cuota - interes)
            saldo_final = _round2(max(saldo - abono_capital, Decimal("0")))
            amortizacion.append(
                AmortizationRow(
                    month_number=mes,
                    saldo_inicial=_round2(saldo),
                    interes=interes,
                    abono_capital=abono_capital,
                    cuota=cuota,
                    saldo_final=saldo_final,
                )
            )
            saldo = saldo - abono_capital

        total_pagado = _round2(cuota * plazo_meses)
        total_intereses = _round2(total_pagado - capital)

        return LoanCalculationResult(
            cuota=cuota,
            total_pagado=total_pagado,
            total_intereses=total_intereses,
            amortizacion=amortizacion,
        )
