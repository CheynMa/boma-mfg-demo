import sys

from sparkenv import get_spark, register_views


def main() -> None:
    if len(sys.argv) < 2:
        print('usage: python tools/query.py "<spark sql>"')
        raise SystemExit(2)
    spark = get_spark("boma-query")
    spark.sparkContext.setLogLevel("OFF")
    register_views(spark)
    spark.sql(sys.argv[1]).show(100, truncate=False)


if __name__ == "__main__":
    main()
