# gamma-feed

Client for [Polymarket Gamma API](https://gamma-api.polymarket.com). Fetches prediction markets and exports structured snapshots.

## Usage

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python cli.py --limit 200 --csv markets.csv --json markets.json
```

```python
from gamma_feed import GammaClient

client = GammaClient()
for market in client.iter_markets(page_size=50, max_pages=4):
    print(market.slug, market.volume)
```

## API surface

- `GammaClient.fetch_markets(limit, offset, active)` — single page
- `GammaClient.iter_markets(page_size, max_pages)` — paginated iterator
- `GammaClient.export_csv` / `export_json` — file export

## Notes

Read-only access to a public API. No authentication required. Suitable as a base for market monitoring, ETL jobs, or research pipelines.
