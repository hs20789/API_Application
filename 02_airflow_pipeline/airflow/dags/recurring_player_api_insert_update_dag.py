import datetime
import logging
from airflow.decorators import dag
from airflow.providers.http.operators.http import HttpOperator
from airflow.operators.python import PythonOperator
from shared_functions import upsert_player_data


def health_check_response(response):
    logging.info(f"Response status code: {response.status_code}")
    logging.info(f"Response body: {response.text}")
    return response.status_code == 200 and response.json() == {
        "message": "API health check successful"
    }


def insert_update_player_data(**context):
    player_json = context["ti"].xcom_pull(task_ids="api_player_query")

    if player_json:
        upsert_player_data(player_json)
    else:
        logging.warning("선수 데이터를 찾지 못했습니다.")


@dag(start_date=datetime.datetime(2024, 8, 7), schedule_interval=None, catchup=False)
def recurring_player_api_insert_update_dag():

    # 태스크: API 상태를 확인하는 태스크
    api_health_check_task = HttpOperator(
        task_id="check_api_health_check_endpoint",
        http_conn_id="sportsworldcentral_url",
        endpoint="/",
        method="GET",
        headers={"Content-Type": "application/json"},
        response_check=health_check_response,
    )

    temp_min_last_changed_date = "2024-04-01"

    # 태스크: API에서 선수 정보를 조회하는 태스크
    api_player_query_task = HttpOperator(
        task_id="api_player_query",
        http_conn_id="sportsworldcentral_url",
        endpoint=(
            f"/v0/players/?skip=0&limit=100000&minimum_last_changed_date={temp_min_last_changed_date}"
        ),
        method="GET",
        headers={"Content-Type": "application/json"},
    )

    # 태스크: 선수 정보를 SQLite에 업서트하는 태스크
    player_sqlite_upsert_task = PythonOperator(
        task_id="player_sqlite_upsert",
        python_callable=insert_update_player_data,
        provide_context=True,
    )

    # 태스크 실행 순서 지정
    api_health_check_task >> api_player_query_task >> player_sqlite_upsert_task


# DAG 인스턴스화
dag_instance = recurring_player_api_insert_update_dag()
