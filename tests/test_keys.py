from boma_mfg.keys import order_key, product_code_key

ORDER_CASES = [
    ("PO-1042", "1042"),
    ("PO-0815", "815"),
    ("PO-1042-R1", "1042-R1"),
    ("1042", "1042"),
    ("0815", "815"),
    ("1042-R1", "1042-R1"),
    ("00001042", "1042"),
    ("00000815", "815"),
    ("00001042-R1", "1042-R1"),
    (" 00001042 ", "1042"),
    ("po-0815", "815"),
    ("00000000", "0"),
    (None, None),
]

PRODUCT_CASES = [
    ("BW-250", "BW-250"),
    ("bw-250", "BW-250"),
    ("pa-150 ", "PA-150"),
    (" HE-200", "HE-200"),
    (None, None),
]


def apply(spark, func, cases):
    df = spark.createDataFrame([(raw,) for raw, _ in cases], "value string")
    return [row[0] for row in df.select(func("value")).collect()]


def test_erp_and_mes_order_numbers_match(spark):
    erp = ["PO-1042", "PO-0815", "PO-1042-R1"]
    mes_old = ["1042", "0815", "1042-R1"]
    mes_new = ["00001042", "00000815", "00001042-R1"]
    keys = [apply(spark, order_key, [(n, None) for n in numbers]) for numbers in (erp, mes_old, mes_new)]
    assert keys[0] == keys[1] == keys[2]


def test_order_key_handles_all_known_formats(spark):
    assert apply(spark, order_key, ORDER_CASES) == [expected for _, expected in ORDER_CASES]


def test_product_code_key_trims_and_uppercases(spark):
    assert apply(spark, product_code_key, PRODUCT_CASES) == [expected for _, expected in PRODUCT_CASES]
