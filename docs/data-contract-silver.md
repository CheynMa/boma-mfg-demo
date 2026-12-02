# Data contract: Silver layer

Lakehouse `lh_silver`, schema `dbo`. Consumers: the Gold warehouse `wh_gold` and the reporting team.

Every Silver table also has the metadata columns `_ingested_at` (timestamp), `_source_system` (string) and `_run_id` (string). All timestamps are UTC.

## silver_product

One row per product. Key: `product_id`.

| Column | Type | Description |
| --- | --- | --- |
| product_id | string | ERP product id |
| product_code | string | Product code, trimmed and upper case |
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
| order_key | string | Normalised order number (`boma_mfg.keys.order_key`), used to join MES events |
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
| mes_key | string | Normalised MES order number (`boma_mfg.keys.order_key`); joins to `silver_production_order.order_key` |
| machine_id | string | Machine that produced |
| event_ts | timestamp | Time of the event |
| qty_good | long | Good units produced |
| qty_scrap | long | Scrapped units |
| operator | string | Operator name |

## silver_inventory_movement

One row per ERP inventory movement with a known product. Key: `movement_id`.

| Column | Type | Description |
| --- | --- | --- |
| movement_id | string | ERP movement id |
| product_code | string | Product code, trimmed and upper case (`boma_mfg.keys.product_code_key`) |
| movement_type | string | `receipt`, `issue` or `adjustment` |
| qty | integer | Moved quantity, always positive |
| movement_ts | timestamp | Time of the movement |

## silver_downtime

One row per MES downtime with a known machine and a valid interval. Key: `downtime_id`.
Missing or unparseable timestamps are invalid; equal start and end times are allowed.

| Column | Type | Description |
| --- | --- | --- |
| downtime_id | string | MES downtime id |
| machine_id | string | Machine that stopped |
| work_center_id | string | Work center from `silver_machine` |
| start_ts | timestamp | Start of downtime |
| end_ts | timestamp | End of downtime |
| reason | string | Reason from the MES |

## silver_dq_exception

One row per record that failed a data quality rule from `config/dq_rules.yml`. Key: `rule_id`, `source_table`, `record_key`.

| Column | Type | Description |
| --- | --- | --- |
| rule_id | integer | Rule id from `config/dq_rules.yml` |
| category | string | `unknown_product`, `orphan_event`, `unknown_machine` (rule 3), or `invalid_interval` (rule 4; start after end or missing/unparseable timestamps) |
| source_table | string | Bronze table of the failing record, e.g. `aps_planned_order`, `mes_production_event`, `mes_downtime_event` or `erp_inventory_movement` |
| record_key | string | Key of the failing record in that table |
| detail | string | Short reason |

## Known deviations

| Table | Contract | Current code | Status |
| --- | --- | --- | --- |
| silver_work_center | `work_center_name` | `WorkCenterName` | The contract name follows the snake_case convention. The notebook `nb_silver_master_data` must be fixed; until then consumers see `WorkCenterName`. |
