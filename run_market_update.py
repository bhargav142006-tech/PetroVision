
from app import fetch_historical_oil_prices

if __name__ == "__main__":
    print("Starting PetroVision market data update...")

    imported_count = fetch_historical_oil_prices()

    print(f"Market data update completed.")
    print(f"New records imported: {imported_count}")
