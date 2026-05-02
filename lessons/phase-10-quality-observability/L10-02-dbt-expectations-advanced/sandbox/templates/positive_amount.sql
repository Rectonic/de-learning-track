-- tests/generic/positive_amount.sql
-- Custom generic test — fails если column_name <= 0.

{% test positive_amount(model, column_name) %}

    SELECT *
    FROM {{ model }}
    WHERE {{ column_name }} <= 0

{% endtest %}
