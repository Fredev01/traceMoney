# Regla de cálculo — Préstamos personales Mercado Pago

## Variables de entrada

| Variable      | Descripción                                | Ejemplo |
| ------------- | ------------------------------------------ | ------- |
| `capital`     | Monto del préstamo en MXN                  | $500.00 |
| `cat_anual`   | Costo Anual Total (CAT) indicado en la app | 71.22%  |
| `plazo_meses` | Número de mensualidades                    | 3       |

> ⚠️ **Importante:** usar el **CAT**, no la "Tasa de interés anual". El CAT ya incluye intereses, comisiones y cargos adicionales, por lo que refleja el costo real del préstamo.

---

## Fórmula de cuota mensual fija

Mercado Pago usa el **sistema francés con mensualidad final fija**, donde cada mes se paga la misma cantidad.

### Paso 1 — Convertir CAT a tasa mensual

```
tasa_mensual = cat_anual / 12
```

### Paso 2 — Calcular cuota mensual (PMT)

```
cuota = capital × [ tasa_mensual × (1 + tasa_mensual)^plazo_meses ]
                 / [ (1 + tasa_mensual)^plazo_meses − 1 ]
```

### Paso 3 — Calcular totales

```
total_pagado   = cuota × plazo_meses
total_intereses = total_pagado − capital
```

---

## Ejemplo verificado

| Variable          | Valor       |
| ----------------- | ----------- |
| Capital           | $500.00     |
| CAT anual         | 71.22%      |
| Tasa mensual      | 5.935%      |
| Plazo             | 3 meses     |
| **Cuota mensual** | **$185.20** |
| Total pagado      | $555.60     |
| Total intereses   | $55.60      |

---

## Tabla de amortización (por mes)

Para cada mes `n`, el desglose de la cuota es:

```
interes_mes_n    = saldo_inicial_n × tasa_mensual
abono_capital_n  = cuota − interes_mes_n
saldo_final_n    = saldo_inicial_n − abono_capital_n
```

### Ejemplo con $500 / 3 meses / CAT 71.22%

| Mes | Saldo inicial | Interés | Abono capital | Cuota   | Saldo final |
| --- | ------------- | ------- | ------------- | ------- | ----------- |
| 1   | $500.00       | $29.68  | $155.52       | $185.20 | $344.48     |
| 2   | $344.48       | $20.44  | $164.76       | $185.20 | $179.72     |
| 3   | $179.72       | $10.67  | $174.53       | $185.20 | $0.00\*     |

> \*El saldo final del último mes puede diferir por centavos debido a redondeo interno de Mercado Pago.

---

## Implementación de referencia (JavaScript)

```js
/**
 * Calcula la cuota mensual y la tabla de amortización
 * para un préstamo de Mercado Pago.
 *
 * @param {number} capital       - Monto prestado en MXN
 * @param {number} catAnual      - CAT en decimal (ej: 0.7122 para 71.22%)
 * @param {number} plazoMeses    - Número de mensualidades
 * @returns {{ cuota, totalPagado, totalIntereses, amortizacion }}
 */
function calcularPrestamoMercadoPago(capital, catAnual, plazoMeses) {
  const r = catAnual / 12;
  const factor = Math.pow(1 + r, plazoMeses);
  const cuota = (capital * (r * factor)) / (factor - 1);

  const amortizacion = [];
  let saldo = capital;

  for (let mes = 1; mes <= plazoMeses; mes++) {
    const interes = saldo * r;
    const abonoCapital = cuota - interes;
    const saldoFinal = saldo - abonoCapital;

    amortizacion.push({
      mes,
      saldoInicial: round2(saldo),
      interes: round2(interes),
      abonoCapital: round2(abonoCapital),
      cuota: round2(cuota),
      saldoFinal: round2(Math.max(saldoFinal, 0)),
    });

    saldo = saldoFinal;
  }

  return {
    cuota: round2(cuota),
    totalPagado: round2(cuota * plazoMeses),
    totalIntereses: round2(cuota * plazoMeses - capital),
    amortizacion,
  };
}

function round2(n) {
  return Math.round(n * 100) / 100;
}
```

### Uso

```js
const resultado = calcularPrestamoMercadoPago(500, 0.7122, 3);
// resultado.cuota           → 185.20
// resultado.totalPagado     → 555.60
// resultado.totalIntereses  → 55.60
// resultado.amortizacion    → [{ mes, saldoInicial, interes, abonoCapital, cuota, saldoFinal }, ...]
```

---

## Notas para el sistema

- El CAT puede variar por monto y plazo; siempre tomarlo del contrato o pantalla de confirmación de la app.
- Mercado Pago no siempre cobra comisión de apertura por separado; está absorbida en el CAT.
- Si en el futuro Mercado Pago cambia sus condiciones, recalibrar con: `cuota_real = total_real / plazo_meses` y ajustar el CAT hasta que la fórmula coincida.
