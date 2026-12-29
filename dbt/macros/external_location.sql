{#- Override de dbt-duckdb: cada capa escribe su Parquet en lake/<capa>/<modelo>.parquet -#}
{%- macro external_location(relation, config) -%}
{{ var('lake') }}/{{ model.fqn[1] }}/{{ relation.identifier }}.parquet
{%- endmacro -%}
