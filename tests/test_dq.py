from boma_mfg.dq import EXCEPTION_COLUMNS, dedupe_events, split_orphan_events, split_unknown_products


def test_split_unknown_products(spark):
    orders = spark.createDataFrame(
        [("PO-0001", "BW-250"), ("PO-0002", "XX-999"), ("PO-0003", None)],
        "order_number string, product_code string",
    )
    products = spark.createDataFrame([("BW-250",), ("HE-200",)], "product_code string")

    valid, exceptions = split_unknown_products(orders, products)

    assert [r.order_number for r in valid.collect()] == ["PO-0001"]
    assert exceptions.columns == EXCEPTION_COLUMNS
    rows = sorted(exceptions.collect(), key=lambda r: r.record_key)
    assert [r.record_key for r in rows] == ["PO-0002", "PO-0003"]
    assert {(r.rule_id, r.category, r.source_table) for r in rows} == {(1, "unknown_product", "aps_planned_order")}


def test_split_orphan_events(spark):
    events = spark.createDataFrame(
        [("E1", "1042"), ("E2", "1042-R1"), ("E3", "9999"), ("E4", None)],
        "event_id string, mes_key string",
    )
    orders = spark.createDataFrame([("1042",), ("1042",), ("1042-R1",)], "order_key string")

    matched, exceptions = split_orphan_events(events, orders)

    assert sorted(r.event_id for r in matched.collect()) == ["E1", "E2"]
    rows = sorted(exceptions.collect(), key=lambda r: r.record_key)
    assert [r.record_key for r in rows] == ["E3", "E4"]
    assert {(r.rule_id, r.category) for r in rows} == {(6, "orphan_event")}


def test_dedupe_events(spark):
    events = spark.createDataFrame(
        [("E1", 10), ("E1", 10), ("E2", 5), ("E3", 7), ("E3", 7), ("E3", 7)],
        "event_id string, qty_good int",
    )

    unique, removed = dedupe_events(events)

    assert removed == 3
    assert sorted(r.event_id for r in unique.collect()) == ["E1", "E2", "E3"]


def test_dedupe_events_without_duplicates(spark):
    events = spark.createDataFrame([("E1", 10), ("E2", 5)], "event_id string, qty_good int")

    unique, removed = dedupe_events(events)

    assert removed == 0
    assert unique.count() == 2
