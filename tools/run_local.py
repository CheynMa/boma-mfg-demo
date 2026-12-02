import shutil
import time
import uuid
from pathlib import Path

import generate_data
from sparkenv import bootstrap_path, get_spark, project_root, register_views

NOTEBOOKS = [
    "nb_bronze_erp",
    "nb_bronze_aps",
    "nb_bronze_mes",
    "nb_silver_master_data",
    "nb_silver_production",
    "nb_silver_inventory",
]


class _Context:
    def __init__(self, run_id: str):
        self._run_id = run_id

    def get(self, key, default=None):
        return self._run_id if key == "currentRunId" else default


class _Runtime:
    def __init__(self, run_id: str):
        self.context = _Context(run_id)


class NotebookUtilsStub:
    def __init__(self, run_id: str):
        self.runtime = _Runtime(run_id)


def run_notebook(name: str, spark, run_id: str) -> None:
    path = project_root() / "fabric" / f"{name}.Notebook" / "notebook-content.py"
    scope = {"spark": spark, "notebookutils": NotebookUtilsStub(run_id), "display": lambda df: df.show()}
    exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), scope)


def build_gold(spark) -> None:
    register_views(spark)
    for sql_file in sorted((project_root() / "tools" / "local_gold").glob("*.sql")):
        spark.sql(sql_file.read_text(encoding="utf-8")).write.format("delta").mode("overwrite").save(
            f".local/gold/{sql_file.stem}"
        )


def summary(spark) -> None:
    register_views(spark)
    print("\nrows per table")
    for layer in ("bronze", "silver", "gold"):
        base = Path(".local") / layer
        for table in sorted(base.iterdir()):
            print(f"  {layer:7s} {table.name:28s} {spark.read.format('delta').load(str(table)).count()}")
    print("\nexceptions per category")
    spark.sql("select category, count(*) as n from silver_dq_exception group by category order by category").show()
    print("production per week")
    spark.sql("select * from vw_plan_vs_actual").show(truncate=False)


def main() -> None:
    started = time.time()
    bootstrap_path()
    shutil.rmtree(".local", ignore_errors=True)
    if not Path("data/seed/erp_product.csv").exists():
        generate_data.main()
    spark = get_spark()
    spark.sparkContext.setLogLevel("OFF")
    run_id = str(uuid.uuid4())
    for name in NOTEBOOKS:
        run_notebook(name, spark, run_id)
    build_gold(spark)
    summary(spark)
    print(f"done in {time.time() - started:.0f}s")


if __name__ == "__main__":
    main()
