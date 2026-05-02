---
tags: [diagram, de-lifecycle, phase-00]
---

# DE Lifecycle map

Связан с [[L00-01-git-as-engineering-tool]], [[L00-03-duckdb-postgres-sandbox]] и всей Phase 00.

> [!info] Mermaid рендерится в Obsidian нативно. Файл назван `.excalidraw.md` чтобы сохранять место для будущего ручного экспорта в Excalidraw — пока используй Mermaid.

```mermaid
flowchart LR
    A[Sources<br/>API · DB · files · events] -->|ingest| B[Raw zone<br/>immutable, partitioned]
    B -->|dedup, validate, normalize| C[Bronze]
    C -->|join, conform, business rules| D[Silver]
    D -->|aggregate, metrics, marts| E[Gold]
    E -->|serve| F[BI · ML · API · Reverse-ETL]

    subgraph Cross-cutting
      G[Orchestration]
      H[Quality]
      I[Observability]
      J[Security]
      K[Cost]
    end

    G -.->|schedules| B
    G -.->|schedules| C
    G -.->|schedules| D
    G -.->|schedules| E
    H -.->|gates| C
    H -.->|gates| D
    H -.->|gates| E
    I -.->|monitors| F
```

## Подписи к узлам

- **Raw zone** — immutable, partitioned by ingest date. Никогда не меняется. Источник истины для replay.
- **Bronze** — dedup, schema validation, типы. Один-к-одному с raw, но clean.
- **Silver** — business entities, conformed dimensions, SCD. Здесь живёт star schema.
- **Gold** — aggregates, metric layer, готовое для BI/API.
- **Cross-cutting** — пять «горизонтальных» забот: orchestration (когда), quality (что правильно), observability (что происходит), security (кто видит), cost (за что платим).

## Что использовать на каждой фазе

| Фаза | Где этот диаграмм нужен |
|---|---|
| Phase 00 | как ментальная карта — куда ты идёшь |
| Phase 04 | при проектировании raw → bronze → silver → gold |
| Phase 06 | при проектировании orchestration |
| Phase 11 | при system design defense |
