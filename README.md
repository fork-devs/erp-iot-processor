# erp-iot-processor

A project created with FastAPI CLI.

## Quick Start

### Start the development server

```bash
uv run fastapi dev
```

Visit http://localhost:8000

### Deploy to FastAPI Cloud

Sign up and log in at https://fastapicloud.com, then deploy with:

```bash
uv run fastapi deploy
```

## Project Structure

- `main.py` - Your FastAPI application
- `pyproject.toml` - Project dependencies

## Learn More

- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [FastAPI Cloud](https://fastapicloud.com)

### Alertas preventivas y citas

El router `/api/v1/iot/alerts` permite consultar, registrar cambios de estado y reservar una cita desde una alerta. Define `FLEET_SERVICE_URL` con el origen de Flota, sin prefijo. El procesador solicita vehículos a `GET /api/v1/vehicles/customer/{id}` y reserva en `PUT /api/v1/appointments/from-alerts/{id}`. Usa la misma asignación y fechas al reintentar una reserva que pudo haberse creado. Valida los escenarios con `uv run --locked pytest -q` bajo Python 3.14.
