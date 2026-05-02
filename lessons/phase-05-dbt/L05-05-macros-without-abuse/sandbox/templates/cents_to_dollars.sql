{% macro cents_to_dollars(cents_col, precision=2) %}
    round(cast({{ cents_col }} as numeric) / 100.0, {{ precision }})
{% endmacro %}
