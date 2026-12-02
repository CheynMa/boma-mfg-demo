from boma_mfg import io
from boma_mfg.inventory import build_silver_inventory_movement

MOVEMENTS = "movement_id string, product_code string, movement_type string, qty int, movement_ts string"


def test_build_silver_inventory_movement(spark, tmp_path, monkeypatch):
    monkeypatch.setattr(io, "ROOT", str(tmp_path))
    spark.createDataFrame([("BW-250",)], "product_code string").write.format("delta").save(
        io.table_path("silver", "silver_product")
    )
    movements = spark.createDataFrame(
        [
            ("IM1", " bw-250", "issue", 10, "2026-04-06T08:00:00"),
            ("IM2", "XX-999", "receipt", 5, "2026-04-06T09:00:00"),
        ],
        MOVEMENTS,
    )
    io.write_bronze(movements, "erp_inventory_movement", "run-1", "erp", "erp_inventory_movement.csv")

    build_silver_inventory_movement(spark, "run-1")
    build_silver_inventory_movement(spark, "run-2")

    rows = (
        io.read_silver(spark, "silver_inventory_movement")
        .selectExpr("movement_id", "product_code", "cast(movement_ts as string) as movement_ts")
        .collect()
    )
    assert [(r.movement_id, r.product_code, r.movement_ts) for r in rows] == [("IM1", "BW-250", "2026-04-06 06:00:00")]
    exceptions = io.read_silver(spark, "silver_dq_exception").collect()
    assert [(r.rule_id, r.category, r.source_table, r.record_key) for r in exceptions] == [
        (1, "unknown_product", "erp_inventory_movement", "IM2")
    ]
