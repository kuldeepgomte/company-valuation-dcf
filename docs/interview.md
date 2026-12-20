# Five-minute interview walkthrough

- **Problem:** Estimate a fictional company's enterprise/equity value based on the cash its operations may generate.
- **Inputs:** 2026 revenue, five growth rates, EBIT margin, tax, depreciation, capex, working capital, WACC and terminal growth.
- **Calculation:** Forecast FCFF → discount each year → discount terminal value → subtract net debt → divide by outstanding shares.
- **Demo:** Open the dashboard, run `python app.py --scenario Bear`, then compare value and the sensitivity table.
- **Why WACC?** It reflects the illustrative required return for debt and equity investors. Higher WACC discounts cash flows more.
- **Why must terminal growth be lower than WACC?** Otherwise the Gordon-growth denominator is zero or negative.
- **Why add cash and subtract debt?** Enterprise value covers operating assets before net debt; equity value belongs to shareholders.
- **What is the biggest limitation?** Forecasts, tax rate, WACC and growth are assumptions, not verified company data. The sensitivity table makes the uncertainty visible.

Study the actual model and reproduce a calculation yourself before an interview. Describe the work as a portfolio demonstration, not professional valuation experience.
