import sys
from pathlib import Path

from delta import configure_spark_with_delta_pip
from pyspark.sql import SparkSession


def get_spark(app: str = "boma-local") -> SparkSession:
    builder = (
        SparkSession.builder.master("local[2]")
        .appName(app)
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.enabled", "false")
        .config("spark.ui.showConsoleProgress", "false")
        .config("spark.driver.extraJavaOptions", "-Dlog4j2.level=OFF")
    )
    return configure_spark_with_delta_pip(builder).getOrCreate()


def register_views(spark: SparkSession, root: str = ".local") -> list[str]:
    names = []
    for layer in ("bronze", "silver", "gold"):
        base = Path(root) / layer
        if not base.exists():
            continue
        for table in sorted(p for p in base.iterdir() if (p / "_delta_log").exists()):
            spark.read.format("delta").load(str(table)).createOrReplaceTempView(table.name)
            names.append(table.name)
    return names


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def bootstrap_path() -> None:
    src = str(project_root() / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
