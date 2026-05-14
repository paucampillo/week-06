# Escenario manual de 5 dias

Escenario recomendado para validar el reto de `week-06/challenge.pdf`.

## Estado inicial esperado

- Manufacturer (`seed-manufacturer.json`): inventario de `pcb = 5`.
- Provider (`seed-provider.json`): `pcb` activo con stock suficiente y `lead_time_days = 3`.

## Dia 1

1. Arrancar provider (`8001`) y manufacturer (`8002`).
2. Crear pedido externo desde manufacturer:
   - `manufacturer-cli purchase create --supplier "ChipSupply Co" --product pcb --qty 50`
3. Verificar:
   - Pedido externo local en manufacturer con `expected_delivery_day = 4`.
   - Pedido remoto existe en provider.

## Dia 2

1. `provider-cli day advance`
2. `manufacturer-cli day advance`
3. Verificar:
   - Pedido remoto cambia a `shipped`.
   - Manufacturer todavia no recibe stock.

## Dia 3

1. `provider-cli day advance`
2. `manufacturer-cli day advance`
3. Verificar:
   - Pedido sigue en transito (`shipped`).

## Dia 4

1. `provider-cli day advance`
2. `manufacturer-cli day advance`
3. Verificacion clave:
   - Inventario de `pcb` en manufacturer pasa de `5` a `55`.
   - Pedido externo local queda `delivered`.
   - Eventos `ORDER_DELIVERED` y `STOCK_UPDATED` visibles en manufacturer.

## Dia 5

1. Crear segundo pedido:
   - `manufacturer-cli purchase create --supplier "ChipSupply Co" --product pcb --qty 20`
2. Avanzar ambos servicios (provider primero, manufacturer despues).
3. Verificar que el segundo pedido queda registrado y progresa de estado.

