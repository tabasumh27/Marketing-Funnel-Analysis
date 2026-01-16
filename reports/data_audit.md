# Data Audit Report

## Row Counts
- MQL: 8000
- Closed Deals: 842

## Column Lists with Inferred Types
### MQL
- mql_id: object
- first_contact_date: object
- landing_page_id: object
- origin: object

### Closed Deals
- mql_id: object
- seller_id: object
- sdr_id: object
- sr_id: object
- won_date: object
- business_segment: object
- lead_type: object
- lead_behaviour_profile: object
- has_company: object
- has_gtin: object
- average_stock: object
- business_type: object
- declared_product_catalog_size: float64
- declared_monthly_revenue: float64

## Missing Values % (Top 20)
| column                        |   null_pct | dataset      |
|:------------------------------|-----------:|:-------------|
| has_company                   |      92.52 | Closed Deals |
| has_gtin                      |      92.4  | Closed Deals |
| average_stock                 |      92.16 | Closed Deals |
| declared_product_catalog_size |      91.81 | Closed Deals |
| lead_behaviour_profile        |      21.02 | Closed Deals |
| business_type                 |       1.19 | Closed Deals |
| origin                        |       0.75 | MQL          |
| lead_type                     |       0.71 | Closed Deals |
| business_segment              |       0.12 | Closed Deals |
| mql_id                        |       0    | MQL          |
| first_contact_date            |       0    | MQL          |
| won_date                      |       0    | Closed Deals |
| sr_id                         |       0    | Closed Deals |
| sdr_id                        |       0    | Closed Deals |
| seller_id                     |       0    | Closed Deals |
| mql_id                        |       0    | Closed Deals |
| landing_page_id               |       0    | MQL          |
| declared_monthly_revenue      |       0    | Closed Deals |

## Duplicate Checks
- Duplicate mql_id in MQL: 0
- Duplicate mql_id in Closed Deals: 0
- Duplicate seller_id in Closed Deals: 0

## Join Integrity
- % of MQLs that match a closed deal: 10.53%
- Number of closed deals without MQL: 0

## Date Coverage
### MQL Dates
- first_contact_date: min=2017-06-14 00:00:00, max=2018-05-31 00:00:00, parse_status=OK

### Closed Deals Dates
- won_date: min=2017-12-05 02:00:00, max=2018-11-14 18:04:19, parse_status=OK

## Data Dictionary
| column_name                   | dataset      | dtype   | description      | notes   |
|:------------------------------|:-------------|:--------|:-----------------|:--------|
| mql_id                        | MQL          | object  | Identifier       |         |
| first_contact_date            | MQL          | object  | Date field       |         |
| landing_page_id               | MQL          | object  | Identifier       |         |
| origin                        | MQL          | object  | Other attribute  |         |
| mql_id                        | Closed Deals | object  | Identifier       |         |
| seller_id                     | Closed Deals | object  | Identifier       |         |
| sdr_id                        | Closed Deals | object  | Identifier       |         |
| sr_id                         | Closed Deals | object  | Identifier       |         |
| won_date                      | Closed Deals | object  | Date field       |         |
| business_segment              | Closed Deals | object  | Business segment |         |
| lead_type                     | Closed Deals | object  | Other attribute  |         |
| lead_behaviour_profile        | Closed Deals | object  | Other attribute  |         |
| has_company                   | Closed Deals | object  | Other attribute  |         |
| has_gtin                      | Closed Deals | object  | Other attribute  |         |
| average_stock                 | Closed Deals | object  | Other attribute  |         |
| business_type                 | Closed Deals | object  | Other attribute  |         |
| declared_product_catalog_size | Closed Deals | float64 | Other attribute  |         |
| declared_monthly_revenue      | Closed Deals | float64 | Other attribute  |         |