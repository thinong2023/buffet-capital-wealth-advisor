# Buffet Capital — Wealth Advisor | Final
## Run in VS Code / Streamlit (Mac or Windows)
1. Extract the ZIP and open the **Buffet_Capital_Final** folder in VS Code.
2. In that folder's terminal:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   python -m streamlit run app.py
   ```
   Windows: use `python` and `.venv\Scripts\activate` instead.
   If Streamlit is already installed in the active environment, the last command is sufficient.
3. Open the localhost URL printed by Streamlit. Stop with Ctrl+C.
4. If migrating from Buffet_Capital_Local, copy your existing data/live.json and data/benchmark_updates.json (if present) into this new data folder **before** starting. Do not overwrite the original folder.

Alternative without Streamlit: `python3 local_server.py` opens http://127.0.0.1:8501; no third-party dependencies. Stop any previous server on the same port. Offline: double-click dashboard.html. No live update in standalone HTML.

## Dashboard
- Overview: approved initial allocation, weekly asset correlation, portfolio-level CAPM/APT-inspired return comparison (effective annual equivalents), historical benchmarks, attribution, regression diagnostics, expandable methodological detail. No goal probability table.
- Market Watch: adjusted OHLC/volume, international-equivalent gold VND/tael, fixed fitted trend and SD bands, current Z. No mean-reversion forecast.
- Trade Advisor: editable NAV, holdings and elapsed months; shared client and market controls, custom return multiplier, trade-size control, Z-score/thesis review, reserve coverage, single Baseline vs Scenario Efficient Frontier, current/proposed/optimal reference portfolios, automatic paired Monte Carlo (5,000 paths), empirical terminal wealth range / distribution.
- Initial approved weights and expected asset growth assumptions unchanged. The unified frontier uses the exact 154-week empirical annual covariance rather than earlier rounded construction covariance; reference weights/volatility may differ slightly from the previous dashboard. Savings is deterministic in the model. CAPM/APT comparison rates use effective annual equivalents, not the earlier arithmetic annualization; neither is a guaranteed realized return.
- Goal attainment uses the remaining horizon, financial goal, contributions, holdings, scenario return, volatility, savings rate and limits entered in the same panel. Extended horizons up to 120 months use additional deterministic pseudorandom historical blocks after 36 months. No automatic orders.

## Market refresh
The service attempts refresh at/after 07:00 Vietnam time each day while running. Click Refresh Market Data for a manual attempt; reload the app to read updates made in the background. Refresh may reset unsaved scenario edits. Only completed dates through yesterday are requested. Failed sources retain the previous valid price. CafeF/Yahoo adapters are unofficial and may change or reject requests. The historical research inputs and Z thresholds remain frozen. Latest price dates and source status are displayed.
Gold uses international GC=F converted to VND/tael, not SJC. Equity OHLC is corporate-action adjusted and anchored to the latest raw quote.
## Files
app.py — Streamlit launcher; local_server.py — stdlib fallback; template.html — dashboard source; dashboard.html — offline standalone; refresh.py — price refresh adapters; data/ — baseline and source CSVs; analysis/ — previous approved simulation and supporting outputs.
This is an academic advisory prototype; outputs depend on assumptions and do not guarantee attainment.
