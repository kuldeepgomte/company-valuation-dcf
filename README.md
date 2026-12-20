# Company valuation & discounted cash flow (DCF)

A compact, reproducible investment-analysis case study for a **fictional** components manufacturer. Forecast five years of unlevered cash flows, compute enterprise and equity value, and see how valuation responds to discount rate and terminal growth. No live market data or recommendation is used.

![Actual generated valuation dashboard](docs/dashboard.png)

![Actual generated scenarios and sensitivity dashboard](docs/sensitivity.png)

[Scenario and sensitivity dashboard](docs/sensitivity.png) · [Forecast CSV](docs/forecast.csv) · [Sensitivity CSV](docs/sensitivity.csv) · [Summary JSON](docs/valuation.json)

## Run the project

Python 3.10+ in a virtual environment:

```sh
pip install -r requirements.txt
python app.py
python app.py --scenario Bear --wacc 0.12 --growth 0.025 --out output/bear
python -m unittest -v
python -m http.server 8000 --bind 127.0.0.1 --directory output
```

Open http://localhost:8000 or open `output/index.html` directly. The PNG files above are actual rendered dashboard outputs from the reproducible base scenario, not mockups.

## How the valuation works

1. Start from fictional 2026 revenue and forecast five annual growth rates.
2. Compute EBIT and tax-adjusted operating profit (NOPAT).
3. Add depreciation, subtract capital spending and the increase in net working capital: **FCFF = NOPAT + D&A − Capex − ΔNWC**.
4. Discount each cash flow with WACC. Apply Gordon growth to year-five FCFF for terminal value and discount that too.
5. Add present values to obtain enterprise value; add cash, subtract debt, then divide by shares outstanding to obtain illustrative value/share.
6. Compare Bear/Base/Bull and a five-by-five sensitivity table.

`data/company.json` contains every assumption. `model.py` contains the calculation and validation; `app.py` turns actual model results into two dashboard views, CSVs, JSON and a local HTML report. The model rejects terminal growth at or above WACC. Tests check key formulas and scenario ordering.

## Limitations

The company, operating assumptions and share count are synthetic. WACC and terminal growth are inputs, not estimates calibrated to market data. No real financial statements, market price, comparable companies, debt schedule or investment recommendation are included. Excel can open the output CSVs, but the calculation engine is Python, not an Excel workbook.

See [Interview walkthrough](docs/interview.md) for a concise demo and questions to practise.
