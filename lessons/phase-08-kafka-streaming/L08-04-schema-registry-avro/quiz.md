# Quiz — L08-04 Schema Registry & Avro

> Confidence до: __ / 6

> [!question] 1. Что хранит Schema Registry и в каком формате?
> [!success]- Ответ
> Schemas (Avro/JSON Schema/Protobuf) с monotonically increasing IDs. Producer кладёт 5-byte header (magic byte + schema_id) перед payload. Consumer достаёт schema по ID из registry с локальным cache.

> [!question] 2. BACKWARD compatibility — что разрешает?
> [!success]- Ответ
> Новый schema читает данные, написанные старым. Deploy ordering: новые consumers первыми, потом новые producers. Default в Confluent. Подходит для 80% случаев.

> [!question] 3. FORWARD compatibility — когда нужен?
> [!success]- Ответ
> Старый schema читает данные нового. Deploy ordering: новые producers первыми, consumers подтянутся. Use case: producer обновляется быстрее, consumers — слегка отстают.

> [!question] 4. TopicNameStrategy default — что это?
> [!success]- Ответ
> Subject = `<topic>-value` (или `-key`). Один schema per topic. Default Confluent. Если нужно multi-event topic → TopicRecordNameStrategy с union types.

> [!question] 5. Avro vs JSON Schema vs Protobuf?
> [!success]- Ответ
> Avro = компактный binary + сильный schema evolution, default для Kafka. JSON Schema = human-readable, толще. Protobuf = компактный + numbered fields, выбирай если уже gRPC в стеке.

> [!question] 6. Field rename при BACKWARD — что делать?
> [!success]- Ответ
> BACKWARD не позволит — это breaking change. Fix: 1) добавить новое поле рядом с deprecated. 2) использовать Avro aliases `"aliases":["amount"]`. 3) bump major version → новый subject + миграция.

> Confidence после: __ / 6
