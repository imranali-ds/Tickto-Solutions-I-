"""Main launcher for the Tickto Solutions Product & Price Affinity Portal."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from src.analytics import compute_and_store_affinities
from src.ingestion import ingest_spreadsheet
from src.server import create_server


def main() -> None:
    default_port = int(os.environ.get("PORT", "8000"))
    default_host = os.environ.get("HOST", "0.0.0.0" if "PORT" in os.environ else "127.0.0.1")

    parser = argparse.ArgumentParser(
        description="Start the Tickto Solutions Product & Price Affinity HTML5 Portal."
    )
    parser.add_argument("--host", default=default_host, help=f"Host to bind (default: {default_host})")
    parser.add_argument("--port", type=int, default=default_port, help=f"Port to bind (default: {default_port})")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    server, ctx = create_server(project_root=root, host=args.host, port=args.port)

    # Seed with bundled sample .xls dataset on first run if NoSQL store is empty
    if ctx.store.count("transactions") == 0:
        sample_xls = ctx.sample_dir / "tickto_retail_behavior.xls"
        if sample_xls.exists():
            ingest_spreadsheet(ctx.store, sample_xls, replace_existing=True)
            compute_and_store_affinities(ctx.store)

    actual_port = server.server_address[1]
    print(f"Tickto Affinity Portal running at http://{args.host}:{actual_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.shutdown()


if __name__ == "__main__":
    main()
