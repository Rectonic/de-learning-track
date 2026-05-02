# C4 Level 1 — Context (Excalidraw stub)

> Открой этот файл в Obsidian с Excalidraw plugin, нарисуй вручную, либо импорти в excalidraw.com.

## Что должно быть на диаграмме

### Внешние системы (5 источников)
- **Postgres OLTP** (Sales orders) → arrow → "Retail 360 Platform"
- **Salesforce CRM** → arrow → ...
- **Stripe Webhooks** → arrow → ...
- **S3 Partner Files** → arrow → ...
- **Kafka Web Clickstream** → arrow → ...

### Центральный бокс
- **Retail 360 Data Platform** (single rounded rectangle, no internals — это L1).

### Downstream consumers
- → arrow → **Tableau** (BI)
- → arrow → **Fraud Detection Service** (microservice)
- → arrow → **Marketing Activation API** (push to MAR tools)
- → arrow → **Data Scientists** (Jupyter via Athena)

### People
- 👤 **Analytics Team** (12 BI users) — uses Tableau.
- 👤 **DE Team** (3 engineers) — operates platform.
- 👤 **Compliance Officer** — uses GDPR delete API.

### Notation
- Solid arrows = data flow.
- Dashed arrows = control / metadata.
- Цветовая легенда: blue = source, green = consumer, gray = platform.

## Excalidraw raw stub

```excalidraw-raw
{
  "type": "excalidraw",
  "version": 2,
  "elements": [
    {"type": "rectangle", "x": 400, "y": 200, "width": 200, "height": 100, "label": "Retail 360 Platform"},
    {"type": "rectangle", "x": 50,  "y": 50,  "width": 150, "height": 60,  "label": "Postgres OLTP"},
    {"type": "rectangle", "x": 50,  "y": 150, "width": 150, "height": 60,  "label": "Salesforce CRM"},
    {"type": "rectangle", "x": 50,  "y": 250, "width": 150, "height": 60,  "label": "Stripe Webhooks"},
    {"type": "rectangle", "x": 50,  "y": 350, "width": 150, "height": 60,  "label": "S3 Partner Files"},
    {"type": "rectangle", "x": 50,  "y": 450, "width": 150, "height": 60,  "label": "Kafka Clickstream"},
    {"type": "rectangle", "x": 800, "y": 100, "width": 150, "height": 60,  "label": "Tableau"},
    {"type": "rectangle", "x": 800, "y": 200, "width": 150, "height": 60,  "label": "Fraud Service"},
    {"type": "rectangle", "x": 800, "y": 300, "width": 150, "height": 60,  "label": "Marketing API"},
    {"type": "rectangle", "x": 800, "y": 400, "width": 150, "height": 60,  "label": "DS / Jupyter"}
  ]
}
```

## Также нужно

- `c4-containers.excalidraw.md` — Level 2: внутренности platform-бокса.
  Containers: S3 (raw/silver/gold zones), Glue Catalog, Athena, dbt, EMR Serverless, MSK, Astronomer Airflow, Marquez, Secrets Manager, IAM.
