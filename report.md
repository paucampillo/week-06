# Week-06 - Supply Chain Part 1

## 1. Resumen

En esta práctica montamos dos aplicaciones separadas que se hablan por API REST:

- Provider: gestiona catálogo, stock, pricing por tiers y órdenes de compra.
- Manufacturer: mantiene la simulación de fábrica (week-05) y ahora compra materiales al provider.

La entrega está organizada como monorepo en `week-06/`, con dos bases de datos SQLite diferentes y ejecución paralela en puertos 8001 y 8002.

## 2. Arquitectura

```mermaid
flowchart LR
    subgraph ProviderApp[Provider app :8001]
        PCLI[provider-cli]
        PAPI[FastAPI /api/*]
        PDB[(provider.db)]
        PCLI --> PAPI
        PAPI --> PDB
    end

    subgraph ManufacturerApp[Manufacturer app :8002]
        MCLI[manufacturer-cli]
        MAPI[FastAPI /simulation, /orders, /suppliers]
        MENG[Simulation Engine]
        MDB[(manufacturer.db)]
        MCLI --> MAPI
        MAPI --> MENG
        MENG --> MDB
    end

    MAPI -- POST/GET orders --> PAPI
    MENG -- polling day advance --> PAPI
```

Separar apps fue importante para no mezclar responsabilidades. Cada servicio tiene eventos propios y estado temporal propio.

## 3. Contrato REST diseñado

API pública del provider implementada:

- `GET /api/catalog`
- `GET /api/stock`
- `POST /api/orders`
- `GET /api/orders`
- `GET /api/orders/{id}`
- `POST /api/day/advance`
- `GET /api/day/current`

Decisiones de contrato:

- En `POST /api/orders` aceptamos `product` como string (sku, nombre o id en string) para simplificar CLI.
- El cálculo de entrega se fija como:
  - `expected_delivery_day = current_day + max(1, lead_time_days)`
- Se evita entrega mismo día.
- Se registran eventos explícitos por transición (`ORDER_PLACED`, `ORDER_SHIPPED`, `ORDER_DELIVERED`, etc).

## 4. Escenario manual de 5 días

Se ejecutó el escenario manual descrito en `docs/scenario-5-days.md`.

Puntos clave observados:

1. Día 1: se crea compra externa de 50 `pcb` desde manufacturer al provider.
2. Días 2 y 3: estado en tránsito.
3. Día 4: se entrega la orden.
4. Día 5: se lanza segundo pedido para repetir flujo.

Comprobación importante del enunciado:

- Inventario de `pcb` en manufacturer pasó de `5` a `55` en día 4 tras recibir 50 unidades.

Dónde mirar resultados:

- Eventos provider: tabla `events` de `provider.db`.
- Eventos manufacturer: tabla `events` de `manufacturer.db`.
- Órdenes externas manufacturer: tabla `external_purchase_orders`.

## 5. Tests y validación

Provider:

- pricing por tiers en fronteras de cantidad.
- `POST /api/orders` con `expected_delivery_day` válido (nunca mismo día).
- transiciones al avanzar día + escritura de eventos.
- round-trip de `export/import`.

Manufacturer:

- lectura de catálogo remoto.
- creación de compra externa con espejo local (`provider_order_id`, estado y día esperado).
- polling en `day advance` que actualiza inventario local.
- manejo de proveedor caído con error claro.

## 6. Uso de IA durante la práctica

La IA ayudó sobretodo en:

- acelerar scaffolding de rutas/CLI.
- generar tests iniciales.
- detectar huecos del contrato al revisar el flujo.

Pero hubo que corregir manualmente varias cosas:

- alineación de seeds para que el caso de día 4 cuadrara exacto.
- detalles de estado y eventos para que no quedaran “saltos” en la historia.
- rutas y nombres finales para que coincidan con lo pedido en el PDF.

## 7. Conclusión

Se completó la parte 1 con los dos servicios hablando entre si, pruebas automáticas y escenario de 5 días funcional.  
La base queda lista para la siguiente fase (más estrategias de compra, resiliencia y UI más completa).

---

Generación de PDF:

```bash
pandoc report.md -o report.pdf --pdf-engine=xelatex -F mermaid-filter
```

En este entregable también se incluye `report.pdf` ya generado.
