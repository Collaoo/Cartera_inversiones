# Portafolio de inversiones — Documentación completa

> Proyecto: sistema de gestión automática de cartera para Interactive Brokers.
> Objetivo: vivienda a 10 años. Chile (CLP/USD).
> Stack: Python + Google Sheets + Gmail (alertas) + Windows Task Scheduler.

---

## Asignación de activos (target)

| Categoría | Target | Instrumentos |
|-----------|:------:|--------------|
| Tech | **36%** | 7 acciones individuales (Máx Sharpe) |
| Emergentes | **14%** | 7 acciones individuales (Máx Sharpe) |
| ETFs | **30%** | VOO (20%) + VXUS (10%) |
| Renta Fija | **10%** | BND (7%) + SHY (3%) |

**Total:** 100% · Rebalanceo mensual automático · Umbral: 5% desviación.

---

## Tech (36%) — Máximo Sharpe (ventana 3y)

Risk-free rate: 4.3% · Vol: 31.92% · Sharpe: 1.451

| Símbolo | Empresa | Intra-categoría | % total |
|---------|---------|:---------------:|:-------:|
| GOOGL | Alphabet | 30.00% | 10.80% |
| TSM | Taiwan Semiconductor | 30.00% | 10.80% |
| PLTR | Palantir | 21.81% | 7.85% |
| NVDA | NVIDIA | 8.64% | 3.11% |
| AVGO | Broadcom | 5.55% | 2.00% |
| ORCL | Oracle | 2.00% | 0.72% |
| AMD | AMD | 2.00% | 0.72% |

---

## Emergentes (14%) — Máximo Sharpe (ventana 3y)

Risk-free rate: 4.3% · Vol: 22.73% · Sharpe: 2.070

| Símbolo | Empresa | País | Intra-categoría | % total |
|---------|---------|:----:|:---------------:|:-------:|
| 000660.KS | SK Hynix | Corea | 30.00% | 4.20% |
| EMBJ | Embraer | Brasil | 28.00% | 3.92% |
| SSNLF | Samsung Electronics | Corea | 23.68% | 3.32% |
| PBR | Petrobras | Brasil | 12.32% | 1.72% |
| BYDDY | BYD | China | 2.00% | 0.28% |
| BABA | Alibaba | China | 2.00% | 0.28% |
| TCEHY | Tencent | China | 2.00% | 0.28% |

**Nota:** ERJ renombrado a **EMBJ** desde Nov 2025. Yahoo Finance backfilled datos históricos.

---

## ETFs (30%)

| Símbolo | Descripción | % total | Fee |
|---------|-------------|:-------:|:---:|
| VOO | S&P 500 (US Large Cap) | 20% | 0.03% |
| VXUS | Total International Stock | 10% | 0.05% |

**Descartados:** VEA, VWO, ICLN, QQQ, VTI, VFV

---

## Renta Fija (10%)

| Símbolo | Descripción | % total | Fee |
|---------|-------------|:-------:|:---:|
| BND | Vanguard Total Bond Market | 7% | 0.03% |
| SHY | iShares 1-3 Year Treasury | 3% | 0.15% |

**Descartados:** TLT, BSV

---

## Metodología de ponderación

- **Tech y Emergentes:** Optimización Máximo Sharpe con `scipy.optimize.minimize` (SLSQP)
  - Ventana: 3 años de datos diarios via `yfinance`
  - Restricciones: sin short (peso ≥ 0), máximo 30% por activo, mínimo 2%
  - Risk-free rate: 4.3% (Treasury 10Y)
- **ETFs y Renta Fija:** Pesos fijos definidos manualmente

---

## Estructura del proyecto

```
Portafolio de inversiones/
├── config/
│   └── settings.py          # Targets, símbolos, pesos, credenciales (.env)
├── src/
│   ├── optimizer.py         # Mínima Varianza + Máximo Sharpe
│   ├── rebalancer.py        # Lógica de desviación vs target + generación de órdenes
│   ├── portfolio_sync.py    # Orquestador mensual
│   ├── broker.py            # Conexión IB API con retry + backoff exponencial
│   └── sheets.py            # Actualización Google Sheets (4 hojas)
├── tests/
│   └── test_rebalancer.py   # 5 tests unitarios (unittest)
├── decisions.md             # Este archivo
└── .env                     # Credenciales (no versionado)
```

---

## Dependencias

```
ib_insync
yfinance>=1.4.1
pandas
numpy
scipy>=1.17.1
gspread
oauth2client
python-dotenv
```

Instalar: `pip install -r requirements.txt`

---

## Configuración para nuevo PC

1. Clonar repositorio
2. Crear `.env` con:
   ```
   IB_ACCOUNT_ID=tu_cuenta
   IB_CLIENT_ID=1
   IB_HOST=127.0.0.1
   IB_PORT=7497
   GSHEET_NAME=Mi Cartera IB
   GSHEET_CREDENTIALS=credentials.json
   GMAIL_SENDER=tu@email.com
   GMAIL_PASSWORD=contraseña_app
   GMAIL_RECIPIENT=alertas@email.com
   MAX_RETRIES=3
   RETRY_BACKOFF=2.0
   LOG_LEVEL=INFO
   LOG_FILE=portfolio.log
   ```
3. `pip install -r requirements.txt`
4. Verificar tests: `python -m unittest discover -s tests -v`
5. Programar tarea en Windows Task Scheduler para `python -m src.portfolio_sync` (ej: 1er día de cada mes)
6. Modo conservador: comentar `broker.execute_orders()` en `portfolio_sync.py`
7. Modo agresivo: descomentar y asegurar IB Gateway/TWS conectado

---

## Notas importantes

- IBKR da acceso directo a KRX (000660.KS) y B3 (EMBJ) desde IBKR Pro
- SSNLF es OTC (Samsung); alternativo: 005930.KS en KRX
- La optimización se re-ejecuta manualmente cuando se desea; no está automatizada
- Risk-free rate (4.3%) debe actualizarse periódicamente según Treasury 10Y
- Evaluar bonos chilenos en UF para cubrir gasto CLP de la vivienda (pendiente)
