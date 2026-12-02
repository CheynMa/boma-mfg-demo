from pyspark.sql import Column
from pyspark.sql import functions as F


def _col(column: str | Column) -> Column:
    return F.col(column) if isinstance(column, str) else column


def product_code_key(column: str | Column) -> Column:
    return F.upper(F.trim(_col(column)))


def order_key(column: str | Column) -> Column:
    return F.regexp_replace(F.upper(F.trim(_col(column))), r"^(PO-)?0*(?=\d)", "")
