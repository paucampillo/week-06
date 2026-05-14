# CLAUDE.md - Estado del proyecto week-06

## Objetivo

Implementar Supply Chain Part 1 con dos aplicaciones separadas:

- Provider (`week-06/provider`) en puerto `8001`.
- Manufacturer (`week-06/manufacturer`) en puerto `8002`.

## Estado actual

- Provider con API REST requerida (`/api/catalog`, `/api/stock`, `/api/orders`, `/api/day/*`).
- Provider con lifecycle explicito de ordenes: `pending -> shipped -> delivered`.
- Provider con campo `buyer` en ordenes y en `POST /api/orders`.
- Provider con CLI (`provider-cli.py`) incluyendo `price set`, `restock`, `day`, `export/import`.
- Manufacturer basado en week-05 y extendido con:
  - configuracion de providers por `MANUFACTURER_PROVIDERS`.
  - cliente HTTP robusto (`src/services/provider_client.py`).
  - modelo local de ordenes externas (`external_purchase_orders`).
  - CLI publica nueva (`manufacturer-cli.py`):
    - `suppliers list`
    - `suppliers catalog`
    - `purchase create`
    - `purchase list`
    - `stock`
  - polling de ordenes externas dentro de `day advance`.

## Regla de simulacion semanal

Avanzar siempre:

1. provider
2. manufacturer

## Seeds relevantes

- Provider: `provider/data/seed-provider.json`.
- Manufacturer: `manufacturer/data/seed-manufacturer.json` (arranca con `pcb=5` para el caso del dia 4).

## Validacion automatica

- `provider/tests`: pricing tiers, expected delivery day, transiciones+eventos, export/import.
- `manufacturer/tests`: catalogo remoto, creacion de compra externa, polling con entrega, error proveedor caido.

## Entregables

- Codigo completo monorepo en `week-06`.
- Documentacion en `README.md` + `docs/`.
- Informe en `report.md` y `report.pdf`.

