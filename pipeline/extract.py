from pathlib import Path
from dataclasses import dataclass
import pandas as pd


# -------------------------------
# API CONFIG & CLIENT (MOCKED)
# -------------------------------

@dataclass
class ApiConfig:
    """
    Configuration for the (mock) SaaS API.

    In a real system this might hold:
      - base_url
      - API key / token
      - timeout settings
    """
    base_url: str
    api_key: str | None = None


class MockSaaSApiClient:
    """
    Mock API client that *pretends* to call an external SaaS API.

    For now, it loads data from local CSV files in the /data folder.
    This gives you an API-style structure that can be swapped to
    real HTTP calls later with minimal changes.
    """

    def __init__(self, config: ApiConfig, data_dir: Path):
        self.config = config
        self.data_dir = data_dir

    def _load_csv(self, filename: str) -> pd.DataFrame:
        path = self.data_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Expected file not found: {path}")
        return pd.read_csv(path)

    def get_customers(self) -> pd.DataFrame:
        """Simulate GET /customers"""
        return self._load_csv("customers.csv")

    def get_plans(self) -> pd.DataFrame:
        """Simulate GET /plans"""
        return self._load_csv("plans.csv")

    def get_subscriptions(self) -> pd.DataFrame:
        """Simulate GET /subscriptions"""
        return self._load_csv("subscriptions.csv")

    def get_usage_events(self) -> pd.DataFrame:
        """Simulate GET /usage-events"""
        return self._load_csv("usage_events.csv")


# -------------------------------
# EXTRACT FUNCTIONS
# -------------------------------

def extract_customers(api_client: MockSaaSApiClient) -> pd.DataFrame:
    return api_client.get_customers()


def extract_plans(api_client: MockSaaSApiClient) -> pd.DataFrame:
    return api_client.get_plans()


def extract_subscriptions(api_client: MockSaaSApiClient) -> pd.DataFrame:
    return api_client.get_subscriptions()


def extract_usage_events(api_client: MockSaaSApiClient) -> pd.DataFrame:
    return api_client.get_usage_events()


def extract_all_from_api(api_client: MockSaaSApiClient) -> dict:
    """
    Main entrypoint for the 'extract' step of the pipeline.

    Returns a dictionary of DataFrames:
        {
          "customers": ...,
          "plans": ...,
          "subscriptions": ...,
          "usage_events": ...
        }
    """
    customers = extract_customers(api_client)
    plans = extract_plans(api_client)
    subscriptions = extract_subscriptions(api_client)
    usage_events = extract_usage_events(api_client)

    return {
        "customers": customers,
        "plans": plans,
        "subscriptions": subscriptions,
        "usage_events": usage_events,
    }


# -------------------------------
# DEBUG / LOCAL TESTING
# -------------------------------

if __name__ == "__main__":
    # project_root = /.../Saas_Data_Pipeline_Project
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"

    print(f"📂 Using data directory: {data_dir}")

    config = ApiConfig(base_url="https://api.mock-saas.local", api_key=None)
    api_client = MockSaaSApiClient(config=config, data_dir=data_dir)

    try:
        data = extract_all_from_api(api_client)
    except FileNotFoundError as e:
        print("❌ Error loading data:", e)
    else:
        print("✅ Data extracted successfully from mock API:")
        for name, df in data.items():
            print(f" - {name}: {df.shape[0]} rows x {df.shape[1]} columns")
