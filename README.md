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
## US08 preventive sensor thresholds

Telemetry can include optional measured OBD values named brake_wear_percent and transmission_temp_c. When present, a brake-wear reading of at least 88% produces ANOMALY_BRAKE_WEAR_WARNING (WARNING), and a transmission reading of at least 115 °C produces ANOMALY_TRANSMISSION_OVERHEAT_CRITICAL (CRITICAL). These are the Sprint acceptance thresholds. Confirm hardware availability and vehicle-specific calibration before using the examples for maintenance decisions. Engine coolant remains an independent input. Legacy frames without these fields continue to work.
