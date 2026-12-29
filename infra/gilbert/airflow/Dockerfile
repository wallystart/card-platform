# Airflow 3 (slim) + Postgres driver + uv. The tasks run the card platform code mounted from ~/card-platform/app,
# with its own venv (UV_PROJECT_ENVIRONMENT), so the host .venv is not touched.
FROM apache/airflow:slim-3.4.1-python3.12
RUN pip install --no-cache-dir "apache-airflow[postgres]==3.4.1" \
      --constraint https://raw.githubusercontent.com/apache/airflow/constraints-3.4.1/constraints-3.12.txt
# uv outside the Airflow constraints (they pin another uv version); it only manages the platform venv
RUN pip install --no-cache-dir uv==0.13.7
