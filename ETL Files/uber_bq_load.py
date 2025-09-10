from mage_ai.data_preparation.repo_manager import get_repo_path
from mage_ai.io.bigquery import BigQuery
from mage_ai.io.config import ConfigFileLoader
from os import path

if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter


@data_exporter
def export_data_to_big_query(data, **kwargs) -> None:
    """
    Export multiple pandas DataFrames (from the transformer) to BigQuery tables.
    Requires a valid io_config.yaml ('default' profile) with BigQuery auth.
    """
    config_path = path.join(get_repo_path(), 'io_config.yaml')
    config_profile = 'default'

    # Build the client once
    bq = BigQuery.with_config(ConfigFileLoader(config_path, config_profile))

    # Export each table
    for key in sorted(data.keys()):  # deterministic order in logs
        df = data[key]
        table_id = f'uber-analytics-469416.uber_data_engineering_project.{key}'

        # Debug: type & shape
        try:
            shape = getattr(df, 'shape', None)
            print(f"[EXPORT] {key}: type={type(df)}, shape={shape}, table={table_id}")
        except Exception:
            print(f"[EXPORT] {key}: (could not read shape)")

        # Skip empties (BigQuery won’t create an empty table reliably)
        if getattr(df, 'empty', True):
            print(f"[SKIP] {key} is empty; not exporting.")
            continue

        # Dims are small → single write; fact_table can be huge → chunk
        if key == 'fact_table':
            CHUNK = 250_000  # tune based on VM/network
            n = len(df)

            # Create (or replace) with a small sample to ensure the table exists and schema is set
            first_end = min(CHUNK, n)
            print(f"[FACT] creating table with first {first_end} rows (WRITE_TRUNCATE)")
            bq.export(
                df.iloc[:first_end],
                table_id,
                if_exists='replace',           # WRITE_TRUNCATE
                create_dataset=True,           # ensure dataset exists
                write_disposition='WRITE_TRUNCATE',
            )

            # Append the rest in chunks
            i = first_end
            while i < n:
                j = min(i + CHUNK, n)
                print(f"[FACT] appending rows {i}:{j} (WRITE_APPEND)")
                bq.export(
                    df.iloc[i:j],
                    table_id,
                    if_exists='append',        # WRITE_APPEND
                )
                i = j

            print(f"[FACT] done: total rows exported = {n}")

        else:
            # Dimensions (replace fully)
            bq.export(
                df,
                table_id,
                if_exists='replace',            # overwrite each run
                create_dataset=True,            # create dataset if missing
                write_disposition='WRITE_TRUNCATE',
            )
            print(f"[DIM] done: {key}")
