from pathlib import Path

from extract import ApiConfig, MockSaaSApiClient, extract_all_from_api
from transform import transform_all
from load import load_step_save_all


def run_pipeline() -> None:
    """
    Orchestrate the full ETL pipeline:

        1) Extract (from mock SaaS API)
        2) Transform (clean + enrich + aggregate)
        3) Load (write CSV + Parquet outputs)
    """
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"

    print("=======================================")
    print("   SaaS Data Pipeline - Full Run")
    print("=======================================")
    print(f"📂 Project root: {project_root}")
    print(f"📂 Data directory: {data_dir}")

    # Extract
    api_cfg = ApiConfig(base_url="https://api.mock-saas.local")
    api_client = MockSaaSApiClient(config=api_cfg, data_dir=data_dir)

    print("\n🟦 Step 1: Extracting data from mock API...")
    raw = extract_all_from_api(api_client)
    print("✅ Extract step complete.")

    # Transform
    print("\n🟨 Step 2: Transforming data...")
    transformed = transform_all(raw)
    print("✅ Transform step complete.")

    # Load
    print("\n🟩 Step 3: Loading data (saving outputs)...")
    load_step_save_all(transformed, project_root=project_root)
    print("✅ Load step complete.")

    print("\n🎉 Pipeline run finished successfully.")


if __name__ == "__main__":
    run_pipeline()
