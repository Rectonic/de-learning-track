#!/usr/bin/env bash
# L08-08 — offset management toolkit. Run inside docker exec retail360-kafka.
set -euo pipefail

BOOTSTRAP="${BOOTSTRAP:-localhost:9092}"
GROUP="${GROUP:-retail360-orders-processor}"
TOPIC="${TOPIC:-orders.events}"

cmd="${1:-help}"

case "$cmd" in
  describe)
    kafka-consumer-groups.sh --bootstrap-server "$BOOTSTRAP" \
        --describe --group "$GROUP"
    ;;

  list-groups)
    kafka-consumer-groups.sh --bootstrap-server "$BOOTSTRAP" --list
    ;;

  reset-earliest)
    # ВНИМАНИЕ: group должна быть offline. --dry-run сначала.
    kafka-consumer-groups.sh --bootstrap-server "$BOOTSTRAP" \
        --group "$GROUP" \
        --reset-offsets --to-earliest --topic "$TOPIC" --dry-run
    echo "Если diff устраивает — повтори с --execute вместо --dry-run"
    ;;

  reset-latest)
    kafka-consumer-groups.sh --bootstrap-server "$BOOTSTRAP" \
        --group "$GROUP" \
        --reset-offsets --to-latest --topic "$TOPIC" --dry-run
    ;;

  reset-datetime)
    # Usage: ./offset_tools.sh reset-datetime "2026-04-25T10:00:00.000"
    when="${2:?need ISO datetime}"
    kafka-consumer-groups.sh --bootstrap-server "$BOOTSTRAP" \
        --group "$GROUP" \
        --reset-offsets --to-datetime "$when" --topic "$TOPIC" --dry-run
    ;;

  reset-offset)
    # Usage: ./offset_tools.sh reset-offset 0 1500   (partition offset)
    p="${2:?partition}"; o="${3:?offset}"
    kafka-consumer-groups.sh --bootstrap-server "$BOOTSTRAP" \
        --group "$GROUP" \
        --reset-offsets --to-offset "$o" --topic "$TOPIC:$p" --dry-run
    ;;

  shift)
    # Usage: ./offset_tools.sh shift -100  (skip back) or +1 (skip poison)
    n="${2:?shift count}"
    kafka-consumer-groups.sh --bootstrap-server "$BOOTSTRAP" \
        --group "$GROUP" \
        --reset-offsets --shift-by "$n" --topic "$TOPIC" --dry-run
    ;;

  topic-offsets)
    # Earliest и latest offset на partition — для построения startingOffsets JSON в Spark.
    kafka-run-class.sh kafka.tools.GetOffsetShell \
        --broker-list "$BOOTSTRAP" --topic "$TOPIC" --time -2
    kafka-run-class.sh kafka.tools.GetOffsetShell \
        --broker-list "$BOOTSTRAP" --topic "$TOPIC" --time -1
    ;;

  delete-checkpoint)
    # Spark replay: удалить checkpoint и стартовать с earliest.
    target="${2:-/tmp/retail360-spark/checkpoints/streaming-basic/}"
    echo "rm -rf $target  # подтверди вручную"
    ;;

  help|*)
    cat <<EOF
Usage: $0 <cmd> [args]

  describe                       Показать offsets/lag для GROUP=$GROUP TOPIC=$TOPIC
  list-groups                    Все consumer groups в кластере
  reset-earliest                 Dry-run reset к началу топика
  reset-latest                   Dry-run reset к концу
  reset-datetime <ISO>           Dry-run reset к моменту времени
  reset-offset <partition> <o>   Dry-run reset partition к offset
  shift <+N|-N>                  Dry-run shift offsets relative
  topic-offsets                  Min/max offsets per partition
  delete-checkpoint [path]       Подсказать команду на удаление Spark checkpoint

Env: BOOTSTRAP, GROUP, TOPIC.
Все reset команды — DRY-RUN. Замени --dry-run на --execute когда уверен.
EOF
    ;;
esac
