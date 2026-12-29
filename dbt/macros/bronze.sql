{# Lee una tabla de bronze particionada por fecha (union_by_name tolera columnas nuevas compatibles). #}
{% macro bronze(path) -%}
read_parquet('{{ var("lake") }}/bronze/{{ path }}/**/*.parquet', union_by_name=true, hive_partitioning=false)
{%- endmacro %}

{% macro recon(name) -%}
read_parquet('{{ var("lake") }}/recon/{{ name }}.parquet')
{%- endmacro %}
