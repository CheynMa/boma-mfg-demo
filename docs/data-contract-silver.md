# Data contract: Silver layer

Lakehouse `lh_silver`, schema `dbo`. Consumers: the Gold warehouse `wh_gold` and the reporting team.

Every Silver table also has the metadata columns `_ingested_at` (timestamp), `_source_system` (string) and `_run_id` (string). All timestamps are UTC.

## silver_product

One row per product. Key: `product_id`.

| Column | Type | Description |
| --- | --- | --- |
| product_id | string | ERP product id |
| product_code | string | Product code, upper case |
| product_name | string | Product name |
| family | string | Product family |

## silver_work_center

One row per work center. Key: `work_center_id`.

| Column | Type | Description |
| --- | --- | --- |
| work_center_id | string | ERP work center id |
| work_center_name | string | Work center name |

## silver_machine

One row per machine. Key: `machine_id`.

| Column | Type | Description |
| --- | --- | --- |
| machine_id | string | ERP machine id |
| work_center_id | string | Work center the machine belongs to |
| machine_name | string | Machine name |

## silver_production_order

One row per ERP production order. Key: `order_number`.

| Column | Type | Description |
| --- | --- | --- |
| order_number | string | ERP order number, e.g. `PO-1042` |
| order_key | string | Normalised order number, used to join MES events |
| product_code | string | Product code |
| planned_qty | integer | Planned quantity |
| planned_start | timestamp | Planned start |
| planned_end | timestamp | Planned end |
| status | string | Order status in the ERP |

## silver_production_event

One row per MES production event that links to an ERP order. Key: `event_id`.

| Column | Type | Description |
| --- | --- | --- |
| event_id | string | MES event id |
| order_number | string | Order number as sent by the MES |
| machine_id | string | Machine that produced |
| event_timestamp | timestamp | Time of the event |
| quantity_good | long | Good units produced |
| qty_scrap | long | Scrapped units |
| operator | string | Operator name |
