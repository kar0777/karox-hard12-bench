You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Row filters (and column masks) not configured in dbt are silently removed since 1.12.0, dropping Unity Catalog policies applied by external governance tools or scripts

### Describe the bug

Running `CREATE OR REPLACE TABLE ... AS SELECT` directly on Databricks **keeps** the existing row filter and column masks on the table.

Running the same rebuild through dbt (`materialized='table'`) **drops the row filter** (column masks are kept). When the model has no `row_filter` config, dbt queries `information_schema.row_filters` and runs `ALTER TABLE ... DROP ROW FILTER` before the `CREATE OR REPLACE` (`drop_row_filter_if_exists()` in `macros/relations/components/row_filter.sql`).

So dbt behaves differently from Databricks for the same statement, and treats row filters and column masks differently. Row filters applied outside dbt (by an admin or a governance tool) are silently removed on every `dbt run`, and every user with SELECT on the table can then read all rows.

### Steps To Reproduce

1. Create a managed Delta table and apply a row filter and a column mask to it outside dbt:

```sql
CREATE OR REPLACE FUNCTION demo_db.dbt.country_filter(country STRING)
RETURN country = 'NL';

CREATE OR REPLACE FUNCTION demo_db.dbt.mask_salary(salary DECIMAL(12,2))
RETURN NULL;

CREATE OR REPLACE TABLE demo_db.dbt.employee_monthly
USING delta
AS
SELECT id AS employee_id,
       element_at(array('NL','UK','US','DE','SG'), cast(id % 5 as int) + 1) AS country,
       cast(30000 + (id * 37) % 90000 as decimal(12,2)) AS salary
FROM range(0, 10000) AS t(id);

ALTER TABLE demo_db.dbt.employee_monthly
  SET ROW FILTER demo_db.dbt.country_filter ON (country);

ALTER TABLE demo_db.dbt.employee_monthly
  ALTER COLUMN salary SET MASK demo_db.dbt.mask_salary;
```

2. Rebuild the table directly in Databricks:

```sql
CREATE OR REPLACE TABLE demo_db.dbt.employee_monthly
USING delta
AS
SELECT id AS employee_id,
       element_at(array('NL','UK','US','DE','SG'), cast(id % 5 as int) + 1) AS country,
       cast(30000 + (id * 37) % 90000 as decimal(12,2)) AS salary
FROM range(0, 10000) AS t(id);
```

`DESCRIBE TABLE EXTENDED demo_db.dbt.employee_monthly` shows the row filter and the column mask are **both kept**.

3. Rebuild the same table with dbt, using a model with no `row_filter` config (`models/employee_monthly.sql`):

```sql
{{ config(materialized='table', file_format='delta') }}

select id as employee_id,
       element_at(array('NL','UK','US','DE','SG'), cast(id % 5 as int) + 1) as country,
       cast(30000 + (id * 37) % 90000 as decimal(12,2)) as salary
from range(0, 10000) as t(id)
```

```
dbt run -s employee_monthly
```

`DESCRIBE TABLE EXTENDED demo_db.dbt.employee_monthly` now shows the **row filter is gone**, while the column mask is still there.

### Expected behavior

dbt should behave like Databricks' `CREATE OR REPLACE`: a model with no `row_filter` config should leave the existing row filter alone, as it already does for column masks.

### Screenshots and log output

From `logs/dbt.log` (`dbt run`, model `employee_monthly` with no `row_filter` config; a row filter applied outside dbt was present on the table before the run):

```
09:55:25.744292 [debug]: Query executed on node model.immuta_demo.employee_monthly:
SELECT
    table_catalog,
    table_schema,
    table_name,
    filter_name,
    target_columns
  FROM `demo_db`.`information_schema`.`row_filters`
  WHERE table_catalog = 'demo_db'
    AND table_schema = 'dbt'
    AND table_name = 'employee_monthly'

09:55:26.551590 [debug]: Query executed on node model.immuta_demo.employee_monthly:
ALTER 
    TABLE
   `demo_db`.`dbt`.`employee_monthly`DROP ROW FILTER

09:55:28.110929 [debug]: Query executed on node model.immuta_demo.employee_monthly:
create or replace table `demo_db`.`dbt`.`employee_monthly`
      using delta
    tblproperties ('delta.enableChangeDataFeed' = 'true' , 'delta.columnMapping.mode' = 'name' , ...)
      as
select
  id as employee_id,
  ...
```

dbt finds the existing filter in `information_schema.row_filters` and drops it before the `CREATE OR REPLACE`. Running the same `CREATE OR REPLACE TABLE ... AS SELECT` directly in Databricks keeps the filter.

### System information

**The output of `dbt --version`:**
```
dbt-oss 2.0.11
```

**The operating system you're using:** macOS

**The output of `python --version`:** N/A (dbt 2.0 engine)

### Additional context

The behaviour comes from `drop_row_filter_if_exists()` in `macros/relations/components/row_filter.sql`, added with row filter support in dbt-databricks 1.12.0 (#1294).

A fix could be to skip the drop when the model doesn't declare `row_filter`, or to put it behind a flag. I'm happy to contribute a PR.
