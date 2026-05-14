# Week-06 - Supply Chain Part 1

Monorepo con dos apps separadas que se hablan por REST:

- `provider` en puerto `8001`
- `manufacturer` en puerto `8002`

## Estructura

```text
week-06/
├─ provider/
│  ├─ src/
│  ├─ data/seed-provider.json
│  ├─ tests/
│  ├─ provider-cli.py
│  └─ requirements.txt
├─ manufacturer/
│  ├─ src/
│  ├─ data/seed-manufacturer.json
│  ├─ tests/
│  ├─ manufacturer-cli.py
│  └─ requirements.txt
├─ docs/
│  ├─ provider-manufacturer-contract.md
│  └─ scenario-5-days.md
├─ report.md
├─ report.pdf
└─ .gitignore
```

## Setup rapido (Windows o Linux)

```bash
cd week-06
python -m venv .venv
```

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Instalacion:

```bash
pip install -r ./provider/requirements.txt -r ./manufacturer/requirements.txt
```

Opcional (limpiar estado local):

```powershell
Remove-Item "$env:TEMP\week06-provider.db*" -Force -ErrorAction SilentlyContinue
Remove-Item "$env:TEMP\week06-manufacturer.db*" -Force -ErrorAction SilentlyContinue
```

## Arranque de servicios

Terminal A:

```bash
cd week-06/provider
python -m src.main
```

Terminal B:

```bash
cd week-06/manufacturer
python -m src.main
```

Swagger:

- Provider: `http://127.0.0.1:8001/docs`
- Manufacturer: `http://127.0.0.1:8002/docs`

## CLI Provider

```bash
cd week-06/provider
python provider-cli.py catalog
python provider-cli.py stock
python provider-cli.py orders list
python provider-cli.py orders show 1
python provider-cli.py price set --product pcb --min-qty 200 --unit-price 24.5
python provider-cli.py restock --product pcb --qty 80
python provider-cli.py day current
python provider-cli.py day advance
python provider-cli.py export --output provider-state.json
python provider-cli.py import --input provider-state.json
python provider-cli.py serve --port 8001
```

## CLI Manufacturer

```bash
cd week-06/manufacturer
python manufacturer-cli.py suppliers list
python manufacturer-cli.py suppliers catalog "ChipSupply Co"
python manufacturer-cli.py purchase create --supplier "ChipSupply Co" --product pcb --qty 50
python manufacturer-cli.py purchase list
python manufacturer-cli.py stock
python manufacturer-cli.py day current
python manufacturer-cli.py day advance
python manufacturer-cli.py serve --port 8002
```

## Escenario minimo (manual)

Terminal C:

```bash
cd week-06
python ./manufacturer/manufacturer-cli.py suppliers list
python ./manufacturer/manufacturer-cli.py suppliers catalog "ChipSupply Co"
python ./manufacturer/manufacturer-cli.py purchase create --supplier "ChipSupply Co" --product pcb --qty 50
python ./provider/provider-cli.py orders list --status pending
```

Avanzar 3 dias (provider primero, manufacturer despues):

```powershell
1..3 | ForEach-Object {
  python .\provider\provider-cli.py day advance | Out-Null
  python .\manufacturer\manufacturer-cli.py day advance | Out-Null
}
```

Comprobar:

```bash
python ./provider/provider-cli.py orders list --status delivered
python ./manufacturer/manufacturer-cli.py stock
```

## Que debes ver

- `suppliers list` devuelve `ChipSupply Co` con `status: ok`
- el pedido creado aparece en provider primero como `pending`
- tras avanzar dias, el pedido termina en `delivered`
- en `manufacturer-cli stock`, `pcb` debe quedar en `55` (5 inicial + 50 recibidas)

## Que debe hacer la practica

- ejecutar dos apps separadas en puertos distintos (`8001` y `8002`)
- colocar pedidos de compra desde manufacturer hacia provider por REST
- exigir producto explicito en procurement (`supplier + product + quantity`)
- recorrer el ciclo de estados de orden (`pending -> shipped -> delivered`)
- reflejar la llegada en inventario local de manufacturer
- usar `capacity_per_day` como capacidad por unidades (no por numero de ordenes)
- no consumir ni entregar mas inventario del disponible
- registrar eventos en ambas bases de datos
- permitir export/import JSON

## Convencion de tiempo

Siempre avanzar dia en este orden:

1. Provider
2. Manufacturer

## Tests

Provider:

```bash
cd week-06/provider
pytest -q
```

Manufacturer:

```bash
cd week-06/manufacturer
pytest -q
```

## Export / Import

- Provider: por CLI (`export`, `import`)
- Manufacturer: por API
  - `GET /simulation/export`
  - `POST /simulation/import` (multipart JSON)

## Troubleshooting (Windows)

- Error `Could not find platform independent libraries <prefix>`:
  - recrea `.venv` usando `py -3.12 -m venv .venv`
- Error `No module named uvicorn`:
  - el venv no tiene dependencias instaladas o no es el correcto
  - activa venv y reinstala requirements
- Error `Provider ... is unreachable`:
  - asegurate de tener provider arrancado en `127.0.0.1:8001`
- Error `Access denied` en carpetas temporales de pytest:
  - cierra procesos Python abiertos y reintenta
  - esas carpetas estan ignoradas en `.gitignore`
