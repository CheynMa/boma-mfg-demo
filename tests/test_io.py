from boma_mfg import io

SCHEMA = "machine_id string, machine_name string"


def test_write_silver_merges_on_key(spark, tmp_path, monkeypatch):
    monkeypatch.setattr(io, "ROOT", str(tmp_path))
    first = spark.createDataFrame([("M-01", "Kookketel 1"), ("M-02", "Kookketel 2")], SCHEMA)
    io.write_silver(spark, first, "silver_machine", ["machine_id"], "run-1")
    second = spark.createDataFrame([("M-02", "Kookketel 2b"), ("M-03", "Snijmachine 1")], SCHEMA)
    io.write_silver(spark, second, "silver_machine", ["machine_id"], "run-2")

    rows = {r.machine_id: (r.machine_name, r._run_id) for r in io.read_silver(spark, "silver_machine").collect()}

    assert rows == {
        "M-01": ("Kookketel 1", "run-1"),
        "M-02": ("Kookketel 2b", "run-2"),
        "M-03": ("Snijmachine 1", "run-2"),
    }
