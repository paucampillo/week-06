"""Argparse CLI for manufacturer operations."""

import argparse
import json

import uvicorn
from sqlmodel import Session, select

from src.models.entities import Inventory, Product

from src.services.database import engine, init_db, load_seed_data
from src.services.external_procurement import (
    create_external_purchase,
    fetch_provider_catalog,
    get_provider_configs,
    list_external_purchases,
)
from src.services.provider_client import ProviderClientError
from src.services.simulation_engine import advance_day, get_sim_state


def _bootstrap() -> None:
    init_db()
    load_seed_data()


def _print(data) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="manufacturer-cli")
    sub = parser.add_subparsers(dest="command", required=True)

    suppliers = sub.add_parser("suppliers")
    suppliers_sub = suppliers.add_subparsers(dest="suppliers_command", required=True)
    suppliers_sub.add_parser("list")
    suppliers_catalog = suppliers_sub.add_parser("catalog")
    suppliers_catalog.add_argument("supplier")

    purchase = sub.add_parser("purchase")
    purchase_sub = purchase.add_subparsers(dest="purchase_command", required=True)
    purchase_create = purchase_sub.add_parser("create")
    purchase_create.add_argument("--supplier", required=True)
    purchase_create.add_argument("--product", required=True)
    purchase_create.add_argument("--qty", required=True, type=int)
    purchase_list = purchase_sub.add_parser("list")
    purchase_list.add_argument("--status", default=None)

    day = sub.add_parser("day")
    day_sub = day.add_subparsers(dest="day_command", required=True)
    day_sub.add_parser("advance")
    day_sub.add_parser("current")

    serve = sub.add_parser("serve")
    serve.add_argument("--port", type=int, default=8002)

    sub.add_parser("stock")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "suppliers":
        if args.suppliers_command == "list":
            provider_rows = []
            for cfg in get_provider_configs():
                row = {"name": cfg.name, "url": cfg.url}
                try:
                    catalog = fetch_provider_catalog(cfg.name)
                    row["status"] = "ok"
                    row["catalog_items"] = len(catalog)
                except (ValueError, ProviderClientError) as exc:
                    row["status"] = "error"
                    row["error"] = str(exc)
                provider_rows.append(row)
            _print(provider_rows)
            return
        if args.suppliers_command == "catalog":
            try:
                _print(fetch_provider_catalog(args.supplier))
            except (ValueError, ProviderClientError) as exc:
                raise SystemExit(str(exc)) from exc
            return

    _bootstrap()

    if args.command == "purchase":
        with Session(engine) as session:
            if args.purchase_command == "create":
                try:
                    order = create_external_purchase(
                        session=session,
                        supplier_name=args.supplier,
                        product_ref=args.product,
                        quantity=args.qty,
                    )
                except (ValueError, ProviderClientError) as exc:
                    raise SystemExit(str(exc)) from exc
                _print(order.model_dump())
                return
            if args.purchase_command == "list":
                rows = [row.model_dump() for row in list_external_purchases(session, status=args.status)]
                _print(rows)
                return

    if args.command == "day":
        with Session(engine) as session:
            if args.day_command == "advance":
                _print(advance_day(session))
                return
            if args.day_command == "current":
                state = get_sim_state(session)
                _print({"current_day": state.current_day})
                return

    if args.command == "stock":
        with Session(engine) as session:
            inventory_rows = session.exec(select(Inventory).order_by(Inventory.product_id.asc())).all()
            output = []
            for row in inventory_rows:
                product = session.get(Product, row.product_id)
                output.append(
                    {
                        "product_id": row.product_id,
                        "product_name": product.name if product else None,
                        "quantity": row.quantity,
                        "reserved": row.reserved,
                        "available": row.quantity - row.reserved,
                    }
                )
            _print(output)
        return

    if args.command == "serve":
        uvicorn.run("src.main:app", host="0.0.0.0", port=args.port, reload=True)
        return


if __name__ == "__main__":
    main()
