from pathlib import Path
import pandas as pd


def _ensure_dir(path: Path) -> None:
    """Create directory if it doesn't exist."""
    path.mkdir(parents=True, exist_ok=True)


def save_tables_as_csv(tables: dict, output_dir: Path) -> None:
    """
    Save each DataFrame in `tables` as a separate CSV file.

    File names will be like:
        customers_clean.csv
        subscriptions_enriched.csv
        ...
    """
    _ensure_dir(output_dir)

    for name, df in tables.items():
        if not isinstance(df, pd.DataFrame):
            continue

        filename = f"{name}.csv"
        path = output_dir / filename
        df.to_csv(path, index=False)
        print(f"💾 Saved {name} to {path}")


def save_tables_as_parquet(tables: dict, output_dir: Path) -> None:
    """
    Optionally save tables as Parquet (more 'real DE').
    """
    _ensure_dir(output_dir)

    for name, df in tables.items():
        if not isinstance(df, pd.DataFrame):
            continue

        filename = f"{name}.parquet"
        path = output_dir / filename
        df.to_parquet(path, index=False)
        print(f"💾 Saved {name} to {path}")


def load_step_save_all(transformed: dict, project_root: Path) -> None:
    """
    Convenience function used by run_pipeline.py

    Writes outputs to:
        <project_root>/outputs/csv/
        <project_root>/outputs/parquet/
    """
    output_root = project_root / "outputs"
    csv_dir = output_root / "csv"
    parquet_dir = output_root / "parquet"

    print(f"📂 Writing CSV outputs to: {csv_dir}")
    save_tables_as_csv(transformed, csv_dir)

    print(f"📂 Writing Parquet outputs to: {parquet_dir}")
    save_tables_as_parquet(transformed, parquet_dir)


# For quick standalone testing:
if __name__ == "__main__":
    from extract import ApiConfig, MockSaaSApiClient, extract_all_from_api
    from transform import transform_all

    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"

    print(f"📂 Using data directory: {data_dir}")

    api_cfg = ApiConfig(base_url="https://api.mock-saas.local")
    api_client = MockSaaSApiClient(config=api_cfg, data_dir=data_dir)

    raw = extract_all_from_api(api_client)
    transformed = transform_all(raw)

    load_step_save_all(transformed, project_root=project_root)
    print("✅ Load step complete.")
