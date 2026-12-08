# zarswap.co.za — SA rates month-end toolbox

Single-page, offline-capable toolbox for South African rates, fed by the JSE month-end master close
(JSE MTM bonds via GEARS, JSE curve inputs, JIBAR / ZARONIA fixings).

## Monthly update
```bash
python tools/add_close.py ~/Downloads/master_close_2026-12-31.csv
git add -A && git commit -m "Close 2026-12-31" && git push
```
The script validates the CSV, stores it in `data/closes/`, and embeds every close into `index.html`
(between `/*DATA:BEGIN*/` and `/*DATA:END*/`). GitHub Pages redeploys on push.
With two or more closes loaded, every Δ on the site becomes month-on-month.

## Live layer
While the page is open it also pulls daily marks, history and BESA/GCH pricing from rbond.co.za (through the `zarswap-api` Cloudflare Worker in `worker.js`) and intraday levels from theYield. The month-end closes below remain the archive and the fallback when the feeds are unreachable.

## What the page computes (in-browser, from the CSV only)
- JIBAR curve: deposits → FRAs → quarterly par swaps (flat-forward bootstrap); ZARONIA OIS curve likewise.
- Svensson fit of the nominal govt curve; rich/cheap residuals; 3M carry + roll vs chosen funding.
- Asset-swap (bond − JIBAR swap) and bond − OIS spreads; JIBAR−ZARONIA basis by tenor.
- Fisher breakevens for every ILB against the fitted nominal curve.
- OIS- and FRA-implied policy path.
- Position risk: DV01, key-rate buckets, scenario P&L, hedge sizing (positions kept in the browser).
- Tools: rate converter, forward rates, swap pricer, bond calculator, bond/swap and curve-trade sizers.
- Data checks: input consistency, bootstrap repricing, outlier moves, missing FRN prices.

Charts are capped at a 20-year term axis. Bond risk is par-equivalent because the close file carries yields,
not coupons. `desk.html` keeps the previous JIBAR→ZARONIA desk.
