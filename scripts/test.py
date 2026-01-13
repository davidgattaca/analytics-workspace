import os
from pathlib import Path

import duckdb
from dotenv import load_dotenv

load_dotenv()

DUCKDB_PATH = os.getenv("DUCKDB_PATH", "data/workspace.duckdb")
PG_ETH_DSN = os.getenv("PG_ETH_DSN")
PG_RELAY_DSN = os.getenv("PG_RELAY_DSN")
ETH_DB = {
    "host": "100.97.146.86",
    "port": 5432,
    "user": "postgres",
    "password": "jNYJpod6hc$7WnX6rL*7N@##",
    "database": "ethereum",
}
TITAN_RELAY_DB = {
    "host":'3.78.104.204',
    "user":'postgres',
    "password":'jNYJpod6hc$7WnX6rL*7N@##',
    "database":'titan_relay'
}
def build_pg_dsn(cfg: dict) -> str:
    return (
        f"host={cfg['host']} "
        f"port={cfg.get('port', 5432)} "
        f"dbname={cfg['database']} "
        f"user={cfg['user']} "
        f"password={cfg['password']}"
    )

def main() -> None:
    # Path(DUCKDB_PATH).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(DUCKDB_PATH)
    eth_dsn = build_pg_dsn(ETH_DB)
    titan_relay_dsn = build_pg_dsn(TITAN_RELAY_DB)
    con.execute("INSTALL postgres;")
    con.execute("LOAD postgres;")
    con.execute(f"ATTACH '{eth_dsn}' AS dwh (TYPE postgres);")
    con.execute(f"ATTACH '{titan_relay_dsn}' AS titan_relay (TYPE postgres);")
    df = con.execute("""
        SELECT * FROM titan_relay.bid_adjustments ba
        JOIN dwh.mined.block mb ON mb.number = ba.block_number
        WHERE mb.timestamp > now() - INTERVAL '7 days'
    """).fetchdf()
    print(df)

if __name__ == "__main__":
    main()
