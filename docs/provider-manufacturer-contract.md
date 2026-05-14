# Contrato REST Provider <-> Manufacturer

## Provider API publica (puerto 8001)

- `GET /api/catalog`
  - Devuelve catalogo con SKU, nombre, precio base, lead time y pricing tiers.
- `GET /api/stock`
  - Devuelve stock actual por SKU (`quantity`, `reserved`, `available`).
- `POST /api/orders`
  - Body:
    - `buyer`: `str` (ejemplo: `manufacturer`).
    - `product`: `str` (SKU, nombre o id como string).
    - `quantity`: `int` (> 0).
  - Respuesta incluye:
    - `id`
    - `buyer`
    - `status`
    - `created_day`
    - `expected_delivery_day`
    - `shipped_day`
    - `delivered_day`
    - `unit_price`
    - `total_price`
- `GET /api/orders`
  - Opcional `?status=pending|shipped|delivered`.
- `GET /api/orders/{id}`
- `POST /api/day/advance`
  - Avanza un dia y procesa transiciones de estado.
- `GET /api/day/current`
  - Dia actual del provider.

## Reglas de negocio del Provider

- `expected_delivery_day = current_day + max(1, lead_time_days)`.
- Nunca hay entrega el mismo dia de creacion.
- Transiciones:
  - `pending -> shipped` (evento `ORDER_SHIPPED`).
  - `shipped -> delivered` cuando `expected_delivery_day <= current_day` (evento `ORDER_DELIVERED`).

## Interfaz publica nueva del Manufacturer (CLI)

- `manufacturer-cli suppliers list`
- `manufacturer-cli suppliers catalog <supplier>`
- `manufacturer-cli purchase create --supplier <name> --product <id|name> --qty <n>`
- `manufacturer-cli purchase list [--status <state>]`
- `manufacturer-cli stock`

## Convencion de tiempo de simulacion

Para evitar desalineacion:

1. Avanzar dia en provider (`provider-cli day advance` o `POST /api/day/advance`).
2. Avanzar dia en manufacturer (`manufacturer-cli day advance` o `POST /simulation/advance`).

El manufacturer hace polling de ordenes externas pendientes durante su `day advance`.

