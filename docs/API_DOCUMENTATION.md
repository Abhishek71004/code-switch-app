# API Documentation

FastAPI publishes interactive Swagger documentation at `/docs` and ReDoc at `/redoc`.

## Key endpoints

- `GET /api/health`
- `POST /api/detect`
- `POST /api/translate`
- `GET /api/languages`
- `GET /api/history`
- `DELETE /api/history/{id}`
- `DELETE /api/history`
- `GET /api/analytics`
- `GET /api/models`

Translation request:

```json
{"text":"Mujhe coding pasand hai","target_language":"en"}
```
