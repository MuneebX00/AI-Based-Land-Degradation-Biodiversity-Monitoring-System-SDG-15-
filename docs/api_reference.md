# API Reference

Base URL: `http://localhost:8000`

All responses follow the standard format:

```json
{
  "success": true,
  "data": { },
  "message": "string",
  "timestamp": "2026-05-19T12:00:00Z"
}
```

---

## POST /api/v1/analyze

Classify land health at given coordinates.

**Request Body:**
```json
{
  "latitude": 31.52,
  "longitude": 74.35,
  "date": "2026-05-01",
  "district": "Lahore"
}
```

**Response `data`:**
```json
{
  "latitude": 31.52,
  "longitude": 74.35,
  "ndvi": 0.5421,
  "land_status": "at_risk",
  "confidence": 0.87,
  "risk_score": 0.55,
  "probabilities": {
    "healthy": 0.1,
    "at_risk": 0.87,
    "degraded": 0.03
  }
}
```

---

## GET /api/v1/forecast

6-month NDVI degradation forecast.

**Query Parameters:**
| Param | Type | Required |
|-------|------|----------|
| latitude | float | Yes |
| longitude | float | Yes |
| district | string | No |

---

## GET /api/v1/recommendations

Conservation action recommendations.

**Query Parameters:**
| Param | Type | Default |
|-------|------|---------|
| latitude | float | required |
| longitude | float | required |
| land_status | string | at_risk |
| risk_score | float | 0.5 |
| drought_index | float | 0.0 |
| district | string | null |

---

## GET /api/v1/trends

Historical NDVI trend data.

**Query Parameters:**
| Param | Type | Default |
|-------|------|---------|
| latitude | float | required |
| longitude | float | required |
| district | string | null |
| months | int | 24 |

---

## Authentication

Include JWT bearer token in production:

```
Authorization: Bearer <token>
```

In development (`DEBUG=True`), authentication is optional.
