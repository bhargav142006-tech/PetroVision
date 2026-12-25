
from app import (
    fetch_historical_oil_prices,
    fetch_indian_fuel_prices
)


if __name__ == "__main__":

    print("======================================")
    print("Starting PetroVision Market Data Update")
    print("======================================")

    # ---------------------------------
    # 1. GLOBAL MARKET DATA
    # ---------------------------------

    print("\nUpdating global crude oil prices...")

    global_count = fetch_historical_oil_prices()

    print(f"Global records imported: {global_count}")

    # ---------------------------------
    # 2. INDIAN MARKET DATA
    # ---------------------------------

    print("\nUpdating Indian petrol and diesel prices...")

    india_count = fetch_indian_fuel_prices()

    print(f"Indian records imported: {india_count}")

    # ---------------------------------
    # 3. FINAL SUMMARY
    # ---------------------------------

    print("\n======================================")
    print("PETROVISION UPDATE COMPLETED")
    print("======================================")

    print(f"Global records: {global_count}")
    print(f"Indian records: {india_count}")

    print(
        f"Total new records: {global_count + india_count}"
    )

