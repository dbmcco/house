# House Event Schema (v1)

All events transmitted via the `house-core` bus must adhere to this JSON-serializable schema to ensure interoperability across the ecosystem.

## Structure

```json
{
  "id": "UUID v4",
  "origin": "string (the agent name)",
  "type": "string (dot-notated category, e.g., 'energy.production_spike')",
  "payload": {
    "//": "Object containing domain-specific telemetry or status data"
  },
  "timestamp": "ISO 8601 string (UTC)"
}
```

## Principles

1.  **Self-Contained**: The `payload` must contain all context necessary for a subscriber to act, minimizing the need for the subscriber to query the origin agent immediately.
2.  **Immutable**: Once an event is emitted, it cannot be modified.
3.  **Lightweight**: Avoid large blobs (e.g., raw image data). For heavy data like camera frames, pass a reference/path instead.
4.  **Dot-Notation Categorization**: Use fine-grained dot notation (e.g., `property.sensor.motion`) to allow agents to subscribe to specific sub-categories via wildcards or prefix matching.

## Example Event

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "origin": "house-energy",
  "type": "energy.production_spike",
  "payload": {
    "value": 12.5,
    "unit": "kW",
    "threshold_exceeded": 1.2
  },
  "timestamp": "2026-06-21T14:30:00Z"
}
```
