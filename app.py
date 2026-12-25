from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime, timedelta, date
import csv
import io
from flask import Response
import mysql.connector
from config import DB_CONFIG
from io import StringIO
import requests
from flask import jsonify
from config import EIA_API_KEY
from flask import request, render_template, redirect, url_for, flash
from werkzeug.security import generate_password_hash
from flask import session
from werkzeug.security import check_password_hash
from functools import wraps
from config import SECRET_KEY
from flask_wtf.csrf import CSRFProtect
from datetime import date
from decimal import Decimal, InvalidOperation
import math
import os
import time


app = Flask(__name__)

app.config["SECRET_KEY"] = SECRET_KEY

# Session security
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Enable secure cookies in production (HTTPS)
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("FLASK_ENV") == "production"
)

app.config["PERMANENT_SESSION_LIFETIME"] = 1800

# Enable CSRF protection
csrf = CSRFProtect(app)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

app.config["SECRET_KEY"] = SECRET_KEY

# Session security
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Keep False for local HTTP development.
# Set True when deploying with HTTPS.
app.config["SESSION_COOKIE_SECURE"] = False


@app.context_processor
def inject_notification_count():

    unread_notification_count = 0

    if "user_id" in session:

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT COUNT(*) AS unread_count
                FROM notifications
                WHERE user_id = %s AND is_read = FALSE
            """, (session["user_id"],))

            result = cursor.fetchone()
            unread_notification_count = result["unread_count"]

        except Exception as e:
            print("Notification Count Error:", e)

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    return {
        "unread_notification_count": unread_notification_count
    }

# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_db_connection():

    try:
        connection = mysql.connector.connect(
            **DB_CONFIG,
            connection_timeout=10,
            autocommit=False
        )

        if connection.is_connected():
            return connection

        app.logger.error("MySQL connection could not be established.")
        return None

    except mysql.connector.Error:
        app.logger.exception("Database connection failed.")
        return None

@app.route("/db-test")
def database_test():
    connection = get_db_connection()

    if connection is None:
        return "Database Connection Failed. Check configuration.", 500

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION(), DATABASE()")
        result = cursor.fetchone()

        cursor.close()
        connection.close()

        return f"""
        PetroVision Database Connected Successfully!
        MySQL Version: {result[0]}
        Database: {result[1]}
        """

    except Exception:
        app.logger.exception("Database test failed.")
        connection.close()
        return "Database test failed.", 500


products = [
    {
        "name": "Petrol",
        "category": "Fuel",
        "raw_material": "Crude oil fractions",
        "process": "Fractional distillation and refining",
        "uses": "Cars and motorcycles"
    },
    {
        "name": "Diesel",
        "category": "Fuel",
        "raw_material": "Gas oil fraction",
        "process": "Distillation and hydrotreating",
        "uses": "Trucks, buses and generators"
    },
    {
        "name": "Kerosene",
        "category": "Fuel",
        "raw_material": "Kerosene fraction",
        "process": "Distillation and purification",
        "uses": "Heating and aviation applications"
    },
    {
        "name": "Ethylene",
        "category": "Petrochemical",
        "raw_material": "Naphtha or ethane",
        "process": "Steam cracking",
        "uses": "Manufacturing plastics"
    },
    {
        "name": "Propylene",
        "category": "Petrochemical",
        "raw_material": "Naphtha or refinery gases",
        "process": "Steam cracking or catalytic cracking",
        "uses": "Manufacturing polypropylene"
    },
    {
        "name": "Polyethylene",
        "category": "Plastic",
        "raw_material": "Ethylene",
        "process": "Polymerisation",
        "uses": "Plastic bags and packaging"
    },
    {
        "name": "Polypropylene",
        "category": "Plastic",
        "raw_material": "Propylene",
        "process": "Polymerisation",
        "uses": "Containers and automotive parts"
    },
    {
        "name": "PVC",
        "category": "Plastic",
        "raw_material": "Ethylene-derived ethylene dichloride",
        "process": "Vinyl chloride production and polymerisation",
        "uses": "Pipes and electrical cables"
    },
    {
        "name": "Polyester",
        "category": "Synthetic",
        "raw_material": "Purified terephthalic acid and ethylene glycol",
        "process": "Polycondensation",
        "uses": "Clothing and textiles"
    },
    {
        "name": "Synthetic Rubber",
        "category": "Synthetic",
        "raw_material": "Petroleum-derived butadiene and other monomers",
        "process": "Polymerisation",
        "uses": "Tyres and footwear"
    },
    {
        "name": "Bitumen",
        "category": "Industrial",
        "raw_material": "Heavy crude oil residue",
        "process": "Vacuum distillation and further processing",
        "uses": "Road construction and roofing"
    },
    {
        "name": "Paraffin Wax",
        "category": "Industrial",
        "raw_material": "Petroleum wax fractions",
        "process": "Dewaxing and purification",
        "uses": "Candles and coatings"
    }
]

india_prices = [
    {
        "name": "Petrol",
        "price": 100.00,
        "unit": "Litre",
        "change": 0.50,
        "market": "India - Demo",
        "source": "Illustrative data",
        "updated": str(date.today())
    },
    {
        "name": "Diesel",
        "price": 90.00,
        "unit": "Litre",
        "change": -0.20,
        "market": "India - Demo",
        "source": "Illustrative data",
        "updated": str(date.today())
    },
    {
        "name": "LPG",
        "price": 900.00,
        "unit": "14.2 kg cylinder",
        "change": 0.00,
        "market": "India - Demo",
        "source": "Illustrative data",
        "updated": str(date.today())
    },
    {
        "name": "Bitumen",
        "price": 45000.00,
        "unit": "Tonne",
        "change": 1.20,
        "market": "India - Demo",
        "source": "Illustrative data",
        "updated": str(date.today())
    }
]

global_prices = [
    {
        "name": "Brent Crude Oil",
        "price": 75.00,
        "unit": "Barrel",
        "change": 1.20,
        "market": "International",
        "source": "Illustrative data",
        "updated": "2026-12-05"
    },
    {
        "name": "WTI Crude Oil",
        "price": 71.00,
        "unit": "Barrel",
        "change": -0.50,
        "market": "United States",
        "source": "Illustrative data",
        "updated": "2026-12-05"
    },
    {
        "name": "Dubai Crude Oil",
        "price": 73.00,
        "unit": "Barrel",
        "change": 0.80,
        "market": "Middle East",
        "source": "Illustrative data",
        "updated": "2026-12-05"
    },
    {
        "name": "Naphtha",
        "price": 650.00,
        "unit": "Metric Tonne",
        "change": 0.40,
        "market": "International",
        "source": "Illustrative data",
        "updated": "2026-12-05"
    }
]


exchange_rate = 85.00  # Illustrative USD to INR exchange rate

comparisons = [
    {
        "name": "Crude Oil Benchmark",
        "india": 6400.00,
        "global_usd": 75.00
    },
    {
        "name": "Diesel",
        "india": 90.00,
        "global_usd": 1.00
    },
    {
        "name": "Petrol",
        "india": 100.00,
        "global_usd": 1.10
    }
]

for item in comparisons:

    item["global_inr"] = item["global_usd"] * exchange_rate

    if item["global_inr"] != 0:
        item["difference"] = (
            (item["india"] - item["global_inr"])
            / item["global_inr"]
        ) * 100
    else:
        item["difference"] = 0

factors = [
    {
        "name": "Crude Oil Price Increase",
        "description": "An increase in crude oil prices can raise refinery input costs.",
        "impact": "Upward pressure on petroleum product prices",
        "market": "Global and India"
    },
    {
        "name": "High Market Demand",
        "description": "Higher demand for petrol, diesel and petrochemicals can tighten supply.",
        "impact": "Possible price increase",
        "market": "Global and India"
    },
    {
        "name": "Supply Shortage",
        "description": "Production interruptions and transport problems can reduce product availability.",
        "impact": "Possible price increase",
        "market": "Global"
    },
    {
        "name": "Currency Depreciation",
        "description": "A weaker Indian rupee makes dollar-priced crude imports more expensive in INR terms.",
        "impact": "Increases import cost",
        "market": "India"
    },
    {
        "name": "Government Taxes",
        "description": "Central and state taxes influence retail fuel prices in India.",
        "impact": "Can increase or decrease retail prices",
        "market": "India"
    },
    {
        "name": "Refinery Shutdown",
        "description": "Maintenance or unexpected shutdowns can reduce petroleum product supply.",
        "impact": "Possible increase in product prices",
        "market": "Global and India"
    },
    {
        "name": "Geopolitical Events",
        "description": "Conflicts, sanctions and shipping disruptions can affect oil supply and transport.",
        "impact": "May increase price volatility",
        "market": "Global"
    }
]

assessment = {
    "title": "Market Conditions Require Monitoring",
    "description": (
        "Petroleum prices depend on crude oil costs, refining margins, "
        "supply, demand, taxes, currency rates and transportation. "
        "A change in crude oil prices does not always produce an "
        "immediate or equal change in final product prices."
    )
}

price_history = [
    {"date": "2026-12-01", "product": "Petrol", "price": 98.00},
    {"date": "2026-12-02", "product": "Petrol", "price": 98.20},
    {"date": "2026-12-03", "product": "Petrol", "price": 98.50},
    {"date": "2026-12-04", "product": "Petrol", "price": 98.80},
    {"date": "2026-12-05", "product": "Petrol", "price": 99.00}
]



# =====================================================
# GLOBAL MARKET - EIA + FRED HISTORICAL IMPORTER
# INCREMENTAL DAILY UPDATE VERSION
# =====================================================


def fetch_historical_oil_prices():

    connection = None
    cursor = None

    imported_count = 0
    updated_count = 0
    unchanged_count = 0

    # ---------------------------------------------
    # CONFIGURATION
    # ---------------------------------------------

    eia_url = (
        "https://api.eia.gov/v2/petroleum/pri/spt/data/"
    )

    fred_url = (
        "https://api.stlouisfed.org/fred/series/observations"
    )

    cutoff_date = (
        datetime.now().date() - timedelta(days=365)
    )

    try:

        print("\n==========================================")
        print("GLOBAL MARKET - DATA IMPORT AND CORRECTION")
        print("==========================================")

        # ---------------------------------------------
        # 1. DATABASE CONNECTION
        # ---------------------------------------------

        connection = get_db_connection()

        if connection is None:
            raise Exception("Database connection failed.")

        cursor = connection.cursor()

        print("Database connected successfully.")

        # ---------------------------------------------
        # 2. COMMON SAVE FUNCTION
        # ---------------------------------------------

        def save_price(
            product_name,
            price,
            observation_date,
            source
        ):

            nonlocal imported_count
            nonlocal updated_count
            nonlocal unchanged_count

            cursor.execute("""
                SELECT price
                FROM price_history
                WHERE product_name = %s
                  AND market = 'Global'
                  AND recorded_date = %s
                  AND source = %s
            """, (
                product_name,
                observation_date,
                source
            ))

            existing_records = cursor.fetchall()

            # -----------------------------------------
            # INSERT NEW RECORD
            # -----------------------------------------

            if not existing_records:

                cursor.execute("""
                    INSERT INTO price_history
                    (
                        product_name,
                        market,
                        price,
                        currency,
                        unit,
                        source,
                        recorded_date,
                        data_type
                    )
                    VALUES (
                        %s, %s, %s, %s,
                        %s, %s, %s, %s
                    )
                """, (
                    product_name,
                    "Global",
                    price,
                    "USD",
                    "barrel",
                    source,
                    observation_date,
                    "historical"
                ))

                imported_count += 1

                return "inserted"

            # -----------------------------------------
            # CHECK WHETHER PRICE HAS CHANGED
            # -----------------------------------------

            old_price = float(existing_records[0][0])

            if abs(old_price - price) > 0.000001:

                # Update all matching duplicate records,
                # if any already exist.

                cursor.execute("""
                    UPDATE price_history
                    SET price = %s
                    WHERE product_name = %s
                      AND market = 'Global'
                      AND recorded_date = %s
                      AND source = %s
                """, (
                    price,
                    product_name,
                    observation_date,
                    source
                ))

                updated_count += 1

                return "updated"

            unchanged_count += 1

            return "unchanged"

        # ---------------------------------------------
        # 3. EIA API KEY
        # ---------------------------------------------

        if not EIA_API_KEY:
            raise Exception("EIA API key is missing.")

        # ---------------------------------------------
        # 4. EIA IMPORT - WTI AND BRENT
        # ---------------------------------------------

        eia_series = {
            "WTI Crude Oil": "RWTC",
            "Brent Crude Oil": "RBRTE"
        }

        for product_name, series_id in eia_series.items():

            print("\n========== EIA IMPORT ==========")
            print("Product:", product_name)
            print("Series:", series_id)

            cursor.execute("""
                SELECT MAX(recorded_date)
                FROM price_history
                WHERE product_name = %s
                  AND market = 'Global'
                  AND source = 'EIA API'
            """, (product_name,))

            result = cursor.fetchone()

            latest_stored_date = (
                result[0] if result else None
            )

            if isinstance(latest_stored_date, datetime):
                latest_stored_date = latest_stored_date.date()

            if latest_stored_date:

                start_date = max(
                    datetime.strptime(
                        "1986-01-01",
                        "%Y-%m-%d"
                    ).date(),
                    latest_stored_date - timedelta(days=7)
                )

            else:

                start_date = cutoff_date

            end_date = datetime.now().date()

            print("Latest stored date:", latest_stored_date)
            print("Fetching from:", start_date)
            print("Fetching until:", end_date)

            # -----------------------------------------
            # EIA API REQUEST
            # -----------------------------------------

            response = requests.get(
                eia_url,
                params={
                    "api_key": EIA_API_KEY,
                    "frequency": "daily",
                    "data[0]": "value",
                    "facets[series][]": series_id,
                    "start": start_date.strftime("%Y-%m-%d"),
                    "end": end_date.strftime("%Y-%m-%d"),
                    "sort[0][column]": "period",
                    "sort[0][direction]": "desc",
                    "length": 5000
                },
                timeout=60
            )

            response.raise_for_status()

            api_data = response.json()

            if api_data.get("error"):
                raise Exception(
                    f"EIA API error: {api_data['error']}"
                )

            observations = (
                api_data.get("response", {})
                .get("data", [])
            )

            print("Records received:", len(observations))

            eia_inserted = 0
            eia_updated = 0
            eia_unchanged = 0

            # -----------------------------------------
            # PROCESS EIA DATA
            # -----------------------------------------

            for item in observations:

                date = item.get("period")
                price = item.get("value")

                if not date or price is None:
                    continue

                observation_date = datetime.strptime(
                    date,
                    "%Y-%m-%d"
                ).date()

                try:
                    price = float(price)

                except (TypeError, ValueError):
                    continue

                if not math.isfinite(price) or price <= 0:
                    continue

                result = save_price(
                    product_name,
                    price,
                    observation_date,
                    "EIA API"
                )

                if result == "inserted":
                    eia_inserted += 1

                elif result == "updated":
                    eia_updated += 1

                else:
                    eia_unchanged += 1

            print("New records:", eia_inserted)
            print("Corrected records:", eia_updated)
            print("Unchanged records:", eia_unchanged)

            print("================================")

        # ---------------------------------------------
        # 5. FRED API - DUBAI CRUDE
        # ---------------------------------------------

        fred_api_key = os.getenv("FRED_API_KEY")

        if not fred_api_key:

            print(
                "\nDubai import skipped: "
                "FRED API key is missing."
            )

        else:

            fred_data = None

            for attempt in range(1, 4):

                try:

                    print(
                        f"\nFRED API connection attempt "
                        f"{attempt}/3..."
                    )

                    response = requests.get(
                        fred_url,
                        params={
                            "series_id": "POILDUBUSDM",
                            "api_key": fred_api_key,
                            "file_type": "json",
                            "observation_start": (
                                cutoff_date.isoformat()
                            ),
                            "sort_order": "asc"
                        },
                        timeout=30
                    )

                    response.raise_for_status()

                    fred_data = response.json()

                    if "error_message" in fred_data:
                        raise ValueError(
                            fred_data["error_message"]
                        )

                    print("FRED API connection successful!")

                    break

                except requests.exceptions.RequestException as error:

                    print(
                        f"FRED attempt {attempt} failed: {error}"
                    )

                    if attempt == 3:
                        raise

                    time.sleep(5)

            # -----------------------------------------
            # PROCESS FRED OBSERVATIONS
            # -----------------------------------------

            if fred_data is not None:

                observations = fred_data.get(
                    "observations",
                    []
                )

                print("\n========== FRED IMPORT ==========")

                print(
                    "Records received from FRED:",
                    len(observations)
                )

                dubai_inserted = 0
                dubai_updated = 0
                dubai_unchanged = 0

                for item in observations:

                    date = item.get("date")
                    price = item.get("value")

                    if (
                        not date
                        or price is None
                        or price == "."
                    ):
                        continue

                    observation_date = datetime.strptime(
                        date,
                        "%Y-%m-%d"
                    ).date()

                    try:
                        price = float(price)

                    except (TypeError, ValueError):
                        continue

                    if not math.isfinite(price) or price <= 0:
                        continue

                    result = save_price(
                        "Dubai Crude Oil",
                        price,
                        observation_date,
                        "IMF via FRED"
                    )

                    if result == "inserted":
                        dubai_inserted += 1

                    elif result == "updated":
                        dubai_updated += 1

                    else:
                        dubai_unchanged += 1

                print("New records:", dubai_inserted)
                print("Corrected records:", dubai_updated)
                print("Unchanged records:", dubai_unchanged)

                print("=================================")

        # ---------------------------------------------
        # 6. COMMIT DATABASE CHANGES
        # ---------------------------------------------

        connection.commit()

        # ---------------------------------------------
        # 7. FINAL SUMMARY
        # ---------------------------------------------

        print("\n==========================================")
        print("GLOBAL MARKET IMPORT SUMMARY")
        print("==========================================")

        print("New records imported:", imported_count)
        print("Existing records corrected:", updated_count)
        print("Unchanged records skipped:", unchanged_count)

        print(
            "Total processed:",
            imported_count + updated_count + unchanged_count
        )

        print("==========================================")

        return imported_count

    except Exception as error:

        if connection:
            connection.rollback()

        print(
            "Global historical import error:",
            error
        )

        raise

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

@app.route("/import-historical-data", methods=["POST"])
@login_required
def import_historical_data():

    if session.get("user_role") != "admin":
        flash("Access denied. Admin permission required.", "danger")
        return redirect(url_for("home"))

    try:
        imported_count = fetch_historical_oil_prices()

        if imported_count > 0:
            flash(
                f"Successfully imported {imported_count} historical records!",
                "success"
            )
        else:
            flash(
                "No new records imported. Records may already exist.",
                "warning"
            )

    except Exception as error:

        print("Import route error:", error)

        flash(
            "Historical data import failed. Check the Flask terminal.",
            "danger"
        )

    return redirect(url_for("historical_reports"))



# =====================================================
# INDIAN MARKET - PPAC HISTORICAL DATA IMPORTER
# INCREMENTAL DAILY UPDATE VERSION
# =====================================================


def fetch_indian_fuel_prices():

    connection = None
    cursor = None

    imported_count = 0
    updated_count = 0
    unchanged_count = 0
    invalid_count = 0

    new_records = []
    updated_records = {}

    # ---------------------------------------------
    # API URLS
    # ---------------------------------------------

    latest_url = (
        "https://india-petroleum-api.vercel.app/v1/prices/latest"
    )

    history_url = (
        "https://india-petroleum-api.vercel.app/v1/prices"
    )

    source_name = "PPAC via India Petroleum API"

    # ---------------------------------------------
    # SUPPORTED CITIES AND FUELS
    # ---------------------------------------------

    cities = {
        "delhi": "Delhi",
        "mumbai": "Mumbai",
        "chennai": "Chennai",
        "kolkata": "Kolkata"
    }

    fuels = ["petrol", "diesel"]

    try:

        print("\n==========================================")
        print("INDIAN MARKET - DATA IMPORT AND CORRECTION")
        print("==========================================")

        # ---------------------------------------------
        # 1. GET LATEST AVAILABLE API DATE
        # ---------------------------------------------

        print("\nChecking latest Indian fuel prices...")

        response = requests.get(
            latest_url,
            timeout=30
        )

        response.raise_for_status()

        latest_json = response.json()

        if not latest_json.get("success"):
            raise Exception(
                "Latest Indian API request failed."
            )

        latest_date = datetime.strptime(
            latest_json["data"]["date"],
            "%Y-%m-%d"
        ).date()

        print("Latest API date:", latest_date)

        # ---------------------------------------------
        # 2. CONNECT TO DATABASE
        # ---------------------------------------------

        print("\nConnecting to database...")

        connection = get_db_connection()

        if connection is None:
            raise Exception(
                "Database connection failed."
            )

        cursor = connection.cursor(dictionary=True)

        print("Database connected successfully.")

        # ---------------------------------------------
        # 3. LOAD EXISTING RECORDS WITH PRICES
        # ---------------------------------------------

        cursor.execute("""
            SELECT
                product_name,
                market,
                price,
                recorded_date
            FROM price_history
            WHERE market IN (
                'Delhi',
                'Mumbai',
                'Chennai',
                'Kolkata'
            )
            AND product_name IN (
                'Petrol',
                'Diesel'
            )
            AND source = %s
            AND recorded_date IS NOT NULL
        """, (source_name,))

        existing_records = {}

        for record in cursor.fetchall():

            existing_date = record["recorded_date"]

            if isinstance(existing_date, datetime):
                existing_date = existing_date.date()

            record_key = (
                record["product_name"],
                record["market"],
                existing_date
            )

            # Preserve the first existing value.
            # If duplicate database rows exist, the
            # correction query below updates all of them.

            if record_key not in existing_records:

                existing_records[record_key] = float(
                    record["price"]
                )

        print(
            "Existing Indian records:",
            len(existing_records)
        )

        # ---------------------------------------------
        # 4. DETERMINE INCREMENTAL START DATE
        # ---------------------------------------------

        first_import_date = datetime.strptime(
            "2017-06-16",
            "%Y-%m-%d"
        ).date()

        if existing_records:

            latest_stored_date = max(
                key[2]
                for key in existing_records
            )

            current_date = max(
                first_import_date,
                latest_stored_date - timedelta(days=7)
            )

            print(
                "Latest stored date:",
                latest_stored_date
            )

            print(
                "Using 7-day overlap for corrections."
            )

        else:

            current_date = first_import_date

            print(
                "No existing records found. "
                "Starting full historical import."
            )

        if current_date > latest_date:

            print("\nDatabase is already up to date.")

            print("Latest API date:", latest_date)

            print(
                "No historical API request required."
            )

            return 0

        print(
            "\nIncremental import starts from:",
            current_date
        )

        print(
            "Incremental import ends at:",
            latest_date
        )

        # ---------------------------------------------
        # 5. FETCH HISTORY IN DATE RANGES
        # ---------------------------------------------

        processed_keys = set()

        while current_date <= latest_date:

            end_date = min(
                current_date + timedelta(days=364),
                latest_date
            )

            print("\n------------------------------------------")

            print(
                f"Fetching {current_date} to {end_date}"
            )

            history_response = requests.get(
                history_url,
                params={
                    "from": current_date.strftime("%Y-%m-%d"),
                    "to": end_date.strftime("%Y-%m-%d")
                },
                timeout=60
            )

            history_response.raise_for_status()

            history_json = history_response.json()

            if not history_json.get("success"):
                raise Exception(
                    f"Historical API failed for {current_date}"
                )

            history = history_json.get("data", [])

            print("Dates received:", len(history))

            # -----------------------------------------
            # 6. PROCESS EACH DATE
            # -----------------------------------------

            for day in history:

                if not day.get("date"):
                    invalid_count += 1
                    continue

                recorded_date = datetime.strptime(
                    day["date"],
                    "%Y-%m-%d"
                ).date()

                for fuel in fuels:

                    fuel_prices = day.get(fuel, {})

                    for city_slug, city_name in cities.items():

                        price = fuel_prices.get(city_slug)

                        if price is None:

                            invalid_count += 1
                            continue

                        try:

                            price = float(price)

                        except (TypeError, ValueError):

                            invalid_count += 1
                            continue

                        if (
                            not math.isfinite(price)
                            or price <= 0
                        ):

                            invalid_count += 1
                            continue

                        product_name = fuel.capitalize()

                        record_key = (
                            product_name,
                            city_name,
                            recorded_date
                        )

                        # Avoid processing the same API
                        # record more than once.

                        if record_key in processed_keys:
                            continue

                        processed_keys.add(record_key)

                        # ---------------------------------
                        # CHECK EXISTING RECORD
                        # ---------------------------------

                        if record_key in existing_records:

                            old_price = existing_records[
                                record_key
                            ]

                            # Check for a price correction.

                            if abs(old_price - price) > 0.000001:

                                updated_records[record_key] = (
                                    price,
                                    product_name,
                                    city_name,
                                    recorded_date
                                )

                                # Keep the latest API value
                                # in memory for duplicate checks.

                                existing_records[record_key] = price

                            else:

                                unchanged_count += 1

                        else:

                            # ---------------------------------
                            # PREPARE NEW RECORD
                            # ---------------------------------

                            new_records.append((
                                product_name,
                                city_name,
                                price,
                                "INR",
                                "litre",
                                source_name,
                                recorded_date,
                                "historical"
                            ))

                            existing_records[record_key] = price

            current_date = end_date + timedelta(days=1)

        # ---------------------------------------------
        # 7. INSERT NEW RECORDS
        # ---------------------------------------------

        if new_records:

            print("\nInserting new Indian records...")

            cursor.executemany("""
                INSERT INTO price_history (
                    product_name,
                    market,
                    price,
                    currency,
                    unit,
                    source,
                    recorded_date,
                    data_type
                )
                VALUES (
                    %s, %s, %s, %s,
                    %s, %s, %s, %s
                )
            """, new_records)

            imported_count = len(new_records)

            print(
                "New records inserted:",
                imported_count
            )

        # ---------------------------------------------
        # 8. UPDATE REVISED HISTORICAL PRICES
        # ---------------------------------------------

        if updated_records:

            print("\nCorrecting existing Indian prices...")

            update_values = list(
                updated_records.values()
            )

            cursor.executemany("""
                UPDATE price_history
                SET price = %s
                WHERE product_name = %s
                  AND market = %s
                  AND recorded_date = %s
                  AND source = %s
            """, [
                (
                    price,
                    product_name,
                    city_name,
                    recorded_date,
                    source_name
                )
                for (
                    price,
                    product_name,
                    city_name,
                    recorded_date
                ) in update_values
            ])

            updated_count = len(updated_records)

            print(
                "Existing records corrected:",
                updated_count
            )

        # ---------------------------------------------
        # 9. COMMIT DATABASE CHANGES
        # ---------------------------------------------

        connection.commit()

        print("\nDatabase changes committed successfully.")

        # ---------------------------------------------
        # 10. FINAL SUMMARY
        # ---------------------------------------------

        print("\n==========================================")
        print("INDIAN MARKET IMPORT SUMMARY")
        print("==========================================")

        print("Latest API date:", latest_date)

        print(
            "New records imported:",
            imported_count
        )

        print(
            "Existing records corrected:",
            updated_count
        )

        print(
            "Unchanged records skipped:",
            unchanged_count
        )

        print(
            "Invalid or missing prices:",
            invalid_count
        )

        print(
            "Total valid records processed:",
            imported_count + updated_count + unchanged_count
        )

        print("==========================================")

        return imported_count

    except Exception as error:

        if connection:
            connection.rollback()

        app.logger.exception(
            "Indian petroleum import failed: %s",
            error
        )

        raise

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


@app.route("/")
@login_required
def home():

    connection = None
    cursor = None

    # =====================================
    # 1. INITIALIZE DASHBOARD VARIABLES
    # =====================================

    dashboard_chart_labels = []
    dashboard_chart_prices = []
    dashboard_chart_brent_prices = []
    dashboard_chart_wti_prices = []

    dashboard_chart_title = "Brent and WTI Crude Oil Price History"

    dashboard_stats = {
        "brent_price": None,
        "wti_price": None,

        "brent_previous": None,
        "wti_previous": None,

        "brent_change": None,
        "wti_change": None,

        "brent_change_percent": None,
        "wti_change_percent": None,

        "brent_direction": "unavailable",
        "wti_direction": "unavailable",

        "total_records": 0,
        "last_updated": "Not available"
    }

    # Historical price summary
    dashboard_summary = {
        "brent_high": None,
        "brent_low": None,
        "brent_average": None,

        "wti_high": None,
        "wti_low": None,
        "wti_average": None
    }

    try:

        # =====================================
        # 2. DATABASE CONNECTION
        # =====================================

        connection = get_db_connection()

        print("DASHBOARD DB CONNECTION:", connection is not None)

        if connection:

            cursor = connection.cursor(dictionary=True)

            # =====================================
            # 3. BRENT CURRENT PRICE
            # =====================================

            cursor.execute("""
                SELECT price, recorded_date
                FROM price_history
                WHERE market = 'Global'
                  AND product_name LIKE '%Brent%'
                  AND price IS NOT NULL
                ORDER BY recorded_date DESC, id DESC
                LIMIT 2
            """)

            brent_records = cursor.fetchall()

            print("BRENT RECORD COUNT:", len(brent_records))

            if brent_records:

                latest_brent = float(brent_records[0]["price"])

                dashboard_stats["brent_price"] = latest_brent

                if len(brent_records) > 1:

                    previous_brent = float(
                        brent_records[1]["price"]
                    )

                    dashboard_stats["brent_previous"] = previous_brent

                    brent_change = latest_brent - previous_brent

                    dashboard_stats["brent_change"] = brent_change

                    if previous_brent != 0:

                        dashboard_stats["brent_change_percent"] = (
                            brent_change / previous_brent
                        ) * 100

                    if brent_change > 0:
                        dashboard_stats["brent_direction"] = "up"

                    elif brent_change < 0:
                        dashboard_stats["brent_direction"] = "down"

                    else:
                        dashboard_stats["brent_direction"] = "stable"

            # =====================================
            # 4. WTI CURRENT PRICE
            # =====================================

            cursor.execute("""
                SELECT price, recorded_date
                FROM price_history
                WHERE market = 'Global'
                  AND product_name LIKE '%WTI%'
                  AND price IS NOT NULL
                ORDER BY recorded_date DESC, id DESC
                LIMIT 2
            """)

            wti_records = cursor.fetchall()

            print("WTI RECORD COUNT:", len(wti_records))

            if wti_records:

                latest_wti = float(wti_records[0]["price"])

                dashboard_stats["wti_price"] = latest_wti

                if len(wti_records) > 1:

                    previous_wti = float(
                        wti_records[1]["price"]
                    )

                    dashboard_stats["wti_previous"] = previous_wti

                    wti_change = latest_wti - previous_wti

                    dashboard_stats["wti_change"] = wti_change

                    if previous_wti != 0:

                        dashboard_stats["wti_change_percent"] = (
                            wti_change / previous_wti
                        ) * 100

                    if wti_change > 0:
                        dashboard_stats["wti_direction"] = "up"

                    elif wti_change < 0:
                        dashboard_stats["wti_direction"] = "down"

                    else:
                        dashboard_stats["wti_direction"] = "stable"

            # =====================================
            # 5. TOTAL DATABASE RECORDS
            # =====================================

            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM price_history
            """)

            count_result = cursor.fetchone()

            if count_result:

                dashboard_stats["total_records"] = (
                    count_result["total"]
                )

            print(
                "DASHBOARD TOTAL RECORDS:",
                dashboard_stats["total_records"]
            )

            # =====================================
            # 6. LATEST DATABASE DATE
            # =====================================

            cursor.execute("""
                SELECT MAX(recorded_date) AS latest_date
                FROM price_history
            """)

            latest = cursor.fetchone()

            if latest and latest["latest_date"]:

                dashboard_stats["last_updated"] = str(
                    latest["latest_date"]
                )

            # =====================================
            # 7. ALL BRENT HISTORICAL RECORDS
            # =====================================

            cursor.execute("""
                SELECT price, recorded_date, id
                FROM price_history
                WHERE market = 'Global'
                  AND product_name LIKE '%Brent%'
                  AND price IS NOT NULL
                ORDER BY recorded_date DESC, id DESC
            """)

            brent_history = cursor.fetchall()

            brent_prices_by_date = {}

            for record in reversed(brent_history):

                recorded_date = record["recorded_date"]

                date_key = (
                    recorded_date.strftime("%Y-%m-%d")
                    if hasattr(recorded_date, "strftime")
                    else str(recorded_date).split(" ")[0][:10]
                )

                # Keep the latest record for each date
                brent_prices_by_date[date_key] = float(
                    record["price"]
                )

            # =====================================
            # 8. ALL WTI HISTORICAL RECORDS
            # =====================================

            cursor.execute("""
                SELECT price, recorded_date, id
                FROM price_history
                WHERE market = 'Global'
                  AND product_name LIKE '%WTI%'
                  AND price IS NOT NULL
                ORDER BY recorded_date DESC, id DESC
            """)

            wti_history = cursor.fetchall()

            wti_prices_by_date = {}

            for record in reversed(wti_history):

                recorded_date = record["recorded_date"]

                date_key = (
                    recorded_date.strftime("%Y-%m-%d")
                    if hasattr(recorded_date, "strftime")
                    else str(recorded_date).split(" ")[0][:10]
                )

                # Keep the latest record for each date
                wti_prices_by_date[date_key] = float(
                    record["price"]
                )

            # =====================================
            # 9. COMBINE BRENT AND WTI DATES
            # =====================================

            all_dates = sorted(
                set(brent_prices_by_date.keys()) |
                set(wti_prices_by_date.keys())
            )

            for date_key in all_dates:

                date_parts = date_key.split("-")

                # Convert YYYY-MM-DD to DD-MM-YYYY
                if len(date_parts) == 3:

                    display_date = (
                        date_parts[2] + "-"
                        + date_parts[1] + "-"
                        + date_parts[0]
                    )

                else:

                    display_date = date_key

                dashboard_chart_labels.append(display_date)

                dashboard_chart_brent_prices.append(
                    brent_prices_by_date.get(date_key)
                )

                dashboard_chart_wti_prices.append(
                    wti_prices_by_date.get(date_key)
                )

            # Keep old variable available
            dashboard_chart_prices = dashboard_chart_brent_prices

            # =====================================
            # 10. HISTORICAL PRICE SUMMARY
            # =====================================

            brent_values = list(
                brent_prices_by_date.values()
            )

            wti_values = list(
                wti_prices_by_date.values()
            )

            # Brent calculations
            if brent_values:

                dashboard_summary["brent_high"] = round(
                    max(brent_values), 2
                )

                dashboard_summary["brent_low"] = round(
                    min(brent_values), 2
                )

                dashboard_summary["brent_average"] = round(
                    sum(brent_values) / len(brent_values), 2
                )

            # WTI calculations
            if wti_values:

                dashboard_summary["wti_high"] = round(
                    max(wti_values), 2
                )

                dashboard_summary["wti_low"] = round(
                    min(wti_values), 2
                )

                dashboard_summary["wti_average"] = round(
                    sum(wti_values) / len(wti_values), 2
                )

            print(
                "DASHBOARD PRICE SUMMARY:",
                dashboard_summary
            )

            # =====================================
            # 11. DEBUG INFORMATION
            # =====================================

            print(
                "ALL BRENT HISTORICAL ROWS:",
                len(brent_history)
            )

            print(
                "ALL WTI HISTORICAL ROWS:",
                len(wti_history)
            )

            print(
                "UNIQUE BRENT DATES:",
                len(brent_prices_by_date)
            )

            print(
                "UNIQUE WTI DATES:",
                len(wti_prices_by_date)
            )

            print(
                "TOTAL DASHBOARD CHART DATES:",
                len(dashboard_chart_labels)
            )

    except Exception:

        app.logger.exception(
            "Error loading dashboard market statistics"
        )

    finally:

        # =====================================
        # 12. CLOSE DATABASE CONNECTION
        # =====================================

        if cursor:

            cursor.close()

        if connection:

            connection.close()

    # =====================================
    # 13. RENDER DASHBOARD
    # =====================================

    return render_template(
        "index.html",

        dashboard_chart_labels=dashboard_chart_labels,

        dashboard_chart_prices=dashboard_chart_prices,

        dashboard_chart_brent_prices=dashboard_chart_brent_prices,

        dashboard_chart_wti_prices=dashboard_chart_wti_prices,

        dashboard_chart_title=dashboard_chart_title,

        dashboard_stats=dashboard_stats,

        dashboard_summary=dashboard_summary
    )



# =====================================================
# PRODUCTS
# =====================================================

@app.route("/products")
def show_products():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            flash(
                "Database connection failed. Please try again later.",
                "danger"
            )
            return redirect(url_for("home"))

        cursor = connection.cursor(dictionary=True)

        # ---------------------------------------------
        # 1. FETCH PRODUCTS
        # ---------------------------------------------

        cursor.execute("""
            SELECT
                id,
                name,
                category,
                raw_material,
                manufacturing_process,
                applications
            FROM products
            ORDER BY name ASC, id ASC
        """)

        products = cursor.fetchall()

        # ---------------------------------------------
        # 2. FETCH CATEGORY STATISTICS
        # ---------------------------------------------

        cursor.execute("""
            SELECT
                category,
                COUNT(*) AS total
            FROM products
            GROUP BY category
            ORDER BY category ASC
        """)

        category_stats = cursor.fetchall()

        # ---------------------------------------------
        # 3. CALCULATE TOTAL PRODUCTS
        # ---------------------------------------------

        total_products = sum(
            int(item["total"])
            for item in category_stats
        )

        # ---------------------------------------------
        # 4. DISPLAY PRODUCTS
        # ---------------------------------------------

        return render_template(
            "products.html",
            products=products,
            category_stats=category_stats,
            total_products=total_products
        )

    except Exception:

        app.logger.exception(
            "Error loading products"
        )

        flash(
            "Unable to load products. Please try again.",
            "danger"
        )

        return redirect(url_for("home"))

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# =====================================================
# PRODUCT DETAILS
# =====================================================

@app.route("/product/<int:product_id>")
def product_details(product_id):

    connection = None
    cursor = None

    try:
        # ---------------------------------------------
        # 1. VALIDATE PRODUCT ID
        # ---------------------------------------------

        if product_id <= 0:
            return "Invalid product ID", 400

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("show_products"))

        cursor = connection.cursor(dictionary=True)

        # ---------------------------------------------
        # 2. FETCH PRODUCT DETAILS
        # ---------------------------------------------

        cursor.execute("""
            SELECT *
            FROM products
            WHERE id = %s
        """, (product_id,))

        product = cursor.fetchone()

        if not product:
            return "Product not found", 404

        # ---------------------------------------------
        # 3. FETCH PRODUCT PRICE HISTORY
        # ---------------------------------------------

        cursor.execute("""
            SELECT
                market,
                price,
                currency,
                unit,
                source,
                recorded_date,
                data_type
            FROM price_history
            WHERE product_name = %s
            ORDER BY recorded_date DESC, id DESC
        """, (product["name"],))

        price_records = cursor.fetchall()

        # ---------------------------------------------
        # 4. VALIDATE PRICE RECORDS
        # ---------------------------------------------

        valid_price_records = []

        for record in price_records:

            try:
                price = float(record["price"])

                if not math.isfinite(price) or price < 0:
                    continue

                record["price"] = price

                valid_price_records.append(record)

            except (TypeError, ValueError):
                continue

        # ---------------------------------------------
        # 5. CALCULATE PRICE STATISTICS
        # ---------------------------------------------

        if valid_price_records:

            valid_prices = [
                record["price"]
                for record in valid_price_records
            ]

            latest_price = valid_prices[0]

            highest_price = round(
                max(valid_prices), 2
            )

            lowest_price = round(
                min(valid_prices), 2
            )

            average_price = round(
                sum(valid_prices) / len(valid_prices),
                2
            )

        else:

            latest_price = 0
            highest_price = 0
            lowest_price = 0
            average_price = 0

        # ---------------------------------------------
        # 6. PREPARE CHART DATA
        # ---------------------------------------------

        chart_records = list(
            reversed(valid_price_records)
        )

        price_chart_labels = [
            record["recorded_date"].strftime("%d-%m-%Y")
            if record["recorded_date"] else "N/A"
            for record in chart_records
        ]

        price_chart_values = [
            record["price"]
            for record in chart_records
        ]

        # ---------------------------------------------
        # 7. DISPLAY PRODUCT DETAILS
        # ---------------------------------------------

        return render_template(
            "product_details.html",
            product=product,
            price_records=valid_price_records,
            price_chart_labels=price_chart_labels,
            price_chart_values=price_chart_values,
            latest_price=latest_price,
            highest_price=highest_price,
            lowest_price=lowest_price,
            average_price=average_price
        )

    except Exception:

        app.logger.exception(
            "Error loading product details"
        )

        flash(
            "Unable to load product details.",
            "danger"
        )

        return redirect(url_for("show_products"))

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# =====================================================
# DOWNLOAD PRODUCT REPORT
# =====================================================

@app.route("/download-product-report/<int:product_id>")
def download_product_report(product_id):
    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("show_products"))

        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT product_name, market, price, currency,
                   unit, source, recorded_date, data_type
            FROM price_history
            WHERE product_name = (
                SELECT name FROM products WHERE id = %s
            )
            ORDER BY recorded_date DESC
        """, (product_id,))

        records = cursor.fetchall()

        if not records:
            return "No price records available for this product.", 404

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            "Product", "Market", "Price", "Currency",
            "Unit", "Source", "Recorded Date", "Data Type"
        ])

        for record in records:
            writer.writerow([
                record["product_name"],
                record["market"],
                record["price"],
                record["currency"],
                record["unit"],
                record["source"],
                record["recorded_date"],
                record["data_type"]
            ])

        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={
                "Content-Disposition":
                    f"attachment; filename=product_report_{product_id}.csv"
            }
        )

    except Exception:
        app.logger.exception("Product report download failed")
        flash("Unable to download the product report.", "danger")
        return redirect(url_for("show_products"))

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# =====================================================
# ADD PRODUCT - ADMIN ONLY
# =====================================================

@app.route("/add-product", methods=["GET", "POST"])
@login_required
def add_product():

    # Admin authorization check
    if session.get("user_role") != "admin":
        flash("Access denied. Only administrators can add products.", "danger")
        return redirect(url_for("home"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        raw_material = request.form.get("raw_material", "").strip()
        process = request.form.get("process", "").strip()
        uses = request.form.get("uses", "").strip()

        # Validate required fields
        if not all([name, category, raw_material, process, uses]):
            flash("Please fill in all product fields.", "warning")
            return redirect(url_for("add_product"))

        connection = None
        cursor = None

        try:
            connection = get_db_connection()

            if connection is None:
                raise Exception("Database connection unavailable.")

            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO products
                (name, category, raw_material,
                 manufacturing_process, applications)
                VALUES (%s, %s, %s, %s, %s)
            """, (name, category, raw_material, process, uses))

            connection.commit()

            flash("Product added successfully.", "success")
            return redirect(url_for("show_products"))

        except Exception:
            app.logger.exception("Error adding product")

            if connection and connection.is_connected():
                connection.rollback()

            flash("Unable to add product. Please try again.", "danger")

        finally:
            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template("add_product.html")

# =====================================================
# DELETE PRODUCT - ADMIN ONLY
# =====================================================

@app.route("/delete-product/<int:product_id>", methods=["POST"])
@login_required
def delete_product(product_id):

    # Admin authorization
    if session.get("user_role") != "admin":
        flash("Access denied. Only administrators can delete products.", "danger")
        return redirect(url_for("home"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            raise Exception("Database connection unavailable.")

        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM products WHERE id = %s",
            (product_id,)
        )

        connection.commit()

        if cursor.rowcount == 0:
            flash("Product not found.", "warning")
        else:
            flash("Product deleted successfully.", "success")

        return redirect(url_for("show_products"))

    except Exception:
        app.logger.exception("Error deleting product")

        if connection and connection.is_connected():
            connection.rollback()

        flash("Unable to delete product. Please try again.", "danger")
        return redirect(url_for("show_products"))

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
# =====================================================
# EDIT PRODUCT
# =====================================================

# =====================================================
# EDIT PRODUCT - ADMIN ONLY
# =====================================================

@app.route("/edit-product/<int:product_id>", methods=["GET", "POST"])
@login_required
def edit_product(product_id):

    # Admin authorization
    if session.get("user_role") != "admin":
        flash("Access denied. Only administrators can edit products.", "danger")
        return redirect(url_for("home"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            raise Exception("Database connection unavailable.")

        cursor = connection.cursor(dictionary=True)

        # Check whether product exists
        cursor.execute(
            "SELECT * FROM products WHERE id = %s",
            (product_id,)
        )

        product = cursor.fetchone()

        if not product:
            flash("Product not found.", "warning")
            return redirect(url_for("show_products"))

        if request.method == "POST":

            name = request.form.get("name", "").strip()
            category = request.form.get("category", "").strip()
            raw_material = request.form.get("raw_material", "").strip()
            process = request.form.get("process", "").strip()
            uses = request.form.get("uses", "").strip()

            # Input validation
            if not all([name, category, raw_material, process, uses]):
                flash("Please fill in all product fields.", "warning")
                return redirect(url_for("edit_product", product_id=product_id))

            cursor.execute("""
                UPDATE products
                SET name = %s,
                    category = %s,
                    raw_material = %s,
                    manufacturing_process = %s,
                    applications = %s
                WHERE id = %s
            """, (
                name,
                category,
                raw_material,
                process,
                uses,
                product_id
            ))

            connection.commit()

            flash("Product updated successfully.", "success")
            return redirect(url_for("show_products"))

        return render_template(
            "edit_product.html",
            product=product
        )

    except Exception:
        app.logger.exception("Error editing product")

        if connection and connection.is_connected():
            connection.rollback()

        flash("Unable to edit product. Please try again.", "danger")
        return redirect(url_for("show_products"))

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# =====================================================
# PRODUCT COMPARISON
# =====================================================

@app.route("/product-comparison", methods=["GET", "POST"])
def product_comparison():

    connection = None
    cursor = None

    products = []
    comparison_records = []

    selected_product1 = ""
    selected_product2 = ""

    comparison_chart_labels = []
    product1_values = []
    product2_values = []

    try:
        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("home"))

        cursor = connection.cursor(dictionary=True)

        # ---------------------------------------------
        # 1. FETCH AVAILABLE PRODUCTS
        # ---------------------------------------------

        cursor.execute("""
            SELECT name
            FROM products
            ORDER BY name ASC
        """)

        products = cursor.fetchall()

        allowed_products = {
            item["name"] for item in products
        }

        # ---------------------------------------------
        # 2. VALIDATE SELECTED PRODUCTS
        # ---------------------------------------------

        if request.method == "POST":

            selected_product1 = (
                request.form.get("product1", "").strip()
            )

            selected_product2 = (
                request.form.get("product2", "").strip()
            )

            if not selected_product1 or not selected_product2:

                flash(
                    "Please select both products.",
                    "warning"
                )

            elif (
                selected_product1 not in allowed_products
                or selected_product2 not in allowed_products
            ):

                selected_product1 = ""
                selected_product2 = ""

                flash(
                    "Invalid product selection.",
                    "danger"
                )

            elif selected_product1 == selected_product2:

                flash(
                    "Please select two different products.",
                    "warning"
                )

            else:

                # -------------------------------------
                # 3. FETCH COMPARISON RECORDS
                # -------------------------------------

                cursor.execute("""
                    SELECT
                        product_name,
                        market,
                        price,
                        currency,
                        unit,
                        recorded_date
                    FROM price_history
                    WHERE product_name IN (%s, %s)
                    ORDER BY recorded_date DESC, id DESC
                """, (
                    selected_product1,
                    selected_product2
                ))

                comparison_records = cursor.fetchall()

                # -------------------------------------
                # 4. FETCH HISTORICAL PRICE DATA
                # -------------------------------------

                cursor.execute("""
                    SELECT
                        product_name,
                        price,
                        recorded_date
                    FROM price_history
                    WHERE product_name IN (%s, %s)
                      AND market = 'India'
                      AND currency = 'INR'
                      AND unit = 'litre'
                    ORDER BY recorded_date ASC, id ASC
                """, (
                    selected_product1,
                    selected_product2
                ))

                history_records = cursor.fetchall()

                # -------------------------------------
                # 5. PREPARE CHART DATA
                # -------------------------------------

                chart_data = {}

                for record in history_records:

                    recorded_date = record["recorded_date"]

                    if recorded_date is None:
                        continue

                    date_label = recorded_date.strftime(
                        "%Y-%m-%d"
                    )

                    try:
                        price = float(record["price"])

                        if not math.isfinite(price):
                            continue

                    except (TypeError, ValueError):
                        continue

                    if date_label not in chart_data:
                        chart_data[date_label] = {}

                    chart_data[date_label][
                        record["product_name"]
                    ] = price

                comparison_chart_labels = sorted(
                    chart_data.keys()
                )

                for date_label in comparison_chart_labels:

                    date_prices = chart_data[date_label]

                    product1_values.append(
                        date_prices.get(selected_product1)
                    )

                    product2_values.append(
                        date_prices.get(selected_product2)
                    )

        # ---------------------------------------------
        # 6. RENDER PRODUCT COMPARISON
        # ---------------------------------------------

        return render_template(
            "product_comparison.html",
            products=products,
            comparison_records=comparison_records,
            selected_product1=selected_product1,
            selected_product2=selected_product2,
            comparison_chart_labels=comparison_chart_labels,
            product1_values=product1_values,
            product2_values=product2_values
        )

    except Exception:

        app.logger.exception(
            "Product comparison error"
        )

        flash(
            "Unable to load product comparison.",
            "danger"
        )

        return redirect(url_for("home"))

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# =====================================================
# MANUFACTURING PROCESS
# =====================================================

@app.route("/process")
def manufacturing_process():
    try:
        assessment = {
            "title": "Petroleum Manufacturing Overview",
            "description": (
                "Petroleum manufacturing involves refining crude oil "
                "into useful products such as petrol, diesel, LPG, "
                "kerosene and petrochemical materials. Different "
                "refining processes are used depending on crude oil "
                "quality and the required final products."
            )
        }

        return render_template(
            "process.html",
            assessment=assessment
        )

    except Exception:
        app.logger.exception("Error loading manufacturing process page")
        flash(
            "Unable to load the manufacturing process page.",
            "danger"
        )
        return redirect(url_for("home"))


# =====================================================
# INDIAN MARKET - PPAC HISTORICAL DATA
# =====================================================

@app.route("/india-market")
def india_market():

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        if connection is None:
            return "India Market Error: Database connection failed.", 500

        cursor = connection.cursor(dictionary=True)

        # ---------------------------------------------
        # 1. FETCH HISTORICAL DATA
        # ---------------------------------------------

        cursor.execute("""
            SELECT
                id,
                product_name,
                market,
                price,
                currency,
                unit,
                source,
                recorded_date,
                data_type
            FROM price_history
            WHERE market IN ('Delhi', 'Mumbai', 'Chennai', 'Kolkata')
              AND product_name IN ('Petrol', 'Diesel')
              AND source = 'PPAC via India Petroleum API'
              AND recorded_date IS NOT NULL
            ORDER BY recorded_date ASC, id ASC
        """)

        history = cursor.fetchall()

        if not history:
            return "India Market Error: No PPAC historical records found.", 404

        cities = ["Delhi", "Mumbai", "Chennai", "Kolkata"]
        fuels = ["Petrol", "Diesel"]

        # ---------------------------------------------
        # 2. VALIDATE DATA
        # ---------------------------------------------

        valid_history = []

        for item in history:

            try:
                price = float(item["price"])

                if not math.isfinite(price) or price <= 0:
                    continue

                recorded_date = item["recorded_date"]

                if recorded_date is None:
                    continue

                item["price"] = price
                valid_history.append(item)

            except (TypeError, ValueError):
                continue

        if not valid_history:
            return "India Market Error: No valid price records found.", 404

        # ---------------------------------------------
        # 3. FIND LATEST AND PREVIOUS RECORDS
        # ---------------------------------------------

        latest_records = {}
        previous_records = {}

        for item in valid_history:

            key = (item["market"], item["product_name"])

            if key in latest_records:
                previous_records[key] = latest_records[key]

            latest_records[key] = item

        # ---------------------------------------------
        # 4. CURRENT PRICE CARDS
        # ---------------------------------------------

        prices = []

        for city in cities:

            for fuel in fuels:

                key = (city, fuel)

                latest = latest_records.get(key)

                if latest is None:
                    continue

                previous = previous_records.get(key)

                price_change = "—"
                change_class = "stable"

                if previous:

                    previous_price = previous["price"]
                    difference = latest["price"] - previous_price

                    percentage = (
                        difference / previous_price * 100
                        if previous_price else 0
                    )

                    price_change = (
                        f"{difference:+.2f} ({percentage:+.2f}%)"
                    )

                    if difference > 0:
                        change_class = "increase"
                    elif difference < 0:
                        change_class = "decrease"

                prices.append({
                    "name": fuel,
                    "price": latest["price"],
                    "currency": latest.get("currency") or "INR",
                    "unit": latest.get("unit") or "litre",
                    "market": city,
                    "source": latest.get("source") or "PPAC",
                    "updated": latest["recorded_date"],
                    "price_change": price_change,
                    "change_class": change_class
                })

        # ---------------------------------------------
        # 5. HISTORICAL CHART DATA
        # ---------------------------------------------

        city_chart_data = {
            "petrol": {
                "Delhi": [],
                "Mumbai": [],
                "Chennai": [],
                "Kolkata": []
            },
            "diesel": {
                "Delhi": [],
                "Mumbai": [],
                "Chennai": [],
                "Kolkata": []
            }
        }

        historical_lookup = {}
        all_dates = set()

        for item in valid_history:

            recorded_date = item["recorded_date"]
            date_key = recorded_date.strftime("%d-%m-%Y")

            fuel_key = item["product_name"].lower()
            city = item["market"]

            all_dates.add(recorded_date)

            historical_lookup[
                (date_key, fuel_key, city)
            ] = item["price"]

        sorted_dates = sorted(all_dates)

        chart_labels = [
            date.strftime("%d-%m-%Y")
            for date in sorted_dates
        ]

        for fuel in ["petrol", "diesel"]:

            for city in cities:

                city_chart_data[fuel][city] = [
                    historical_lookup.get(
                        (
                            date.strftime("%d-%m-%Y"),
                            fuel,
                            city
                        )
                    )
                    for date in sorted_dates
                ]

        # ---------------------------------------------
        # 6. LATEST CITY-WISE PRICES
        # ---------------------------------------------

        petrol_prices = []
        diesel_prices = []

        for city in cities:

            petrol = latest_records.get((city, "Petrol"))
            diesel = latest_records.get((city, "Diesel"))

            if petrol:
                petrol_prices.append({
                    "city": city,
                    "price": petrol["price"]
                })

            if diesel:
                diesel_prices.append({
                    "city": city,
                    "price": diesel["price"]
                })

        # ---------------------------------------------
        # 7. PETROL STATISTICS
        # ---------------------------------------------

        petrol_statistics = {
            "highest_city": "N/A",
            "highest_price": 0,
            "lowest_city": "N/A",
            "lowest_price": 0,
            "average_price": 0
        }

        if petrol_prices:

            highest = max(petrol_prices, key=lambda x: x["price"])
            lowest = min(petrol_prices, key=lambda x: x["price"])

            petrol_statistics = {
                "highest_city": highest["city"],
                "highest_price": highest["price"],
                "lowest_city": lowest["city"],
                "lowest_price": lowest["price"],
                "average_price": round(
                    sum(x["price"] for x in petrol_prices)
                    / len(petrol_prices),
                    2
                )
            }

        # ---------------------------------------------
        # 8. DIESEL STATISTICS
        # ---------------------------------------------

        diesel_statistics = {
            "highest_city": "N/A",
            "highest_price": 0,
            "lowest_city": "N/A",
            "lowest_price": 0,
            "average_price": 0
        }

        if diesel_prices:

            highest = max(diesel_prices, key=lambda x: x["price"])
            lowest = min(diesel_prices, key=lambda x: x["price"])

            diesel_statistics = {
                "highest_city": highest["city"],
                "highest_price": highest["price"],
                "lowest_city": lowest["city"],
                "lowest_price": lowest["price"],
                "average_price": round(
                    sum(x["price"] for x in diesel_prices)
                    / len(diesel_prices),
                    2
                )
            }

        # ---------------------------------------------
        # 9. SUMMARY STATISTICS
        # ---------------------------------------------

        india_statistics = {

            "total_cities": len(set(
                item["market"] for item in prices
            )),

            "total_price_records": len(valid_history),

            "total_petrol_records": sum(
                1 for item in valid_history
                if item["product_name"] == "Petrol"
            ),

            "total_diesel_records": sum(
                1 for item in valid_history
                if item["product_name"] == "Diesel"
            ),

            "latest_update": max(
                item["recorded_date"]
                for item in valid_history
            )
        }

        # ---------------------------------------------
        # 10. RENDER TEMPLATE
        # ---------------------------------------------

    
        return render_template(
            "prices.html",
            prices=prices,
            chart_labels=chart_labels,
            city_chart_data=city_chart_data,
            petrol_statistics=petrol_statistics,
            diesel_statistics=diesel_statistics,
            india_statistics=india_statistics,

            # City-wise comparison chart data
            petrol_comparison=petrol_prices,
            diesel_comparison=diesel_prices
        )
    except Exception as e:

        app.logger.exception("Indian market error")

        return f"India Market Error: {repr(e)}", 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            try:
                connection.close()
            except Exception:
                pass

# =====================================================
# INDIAN MARKET - EXPORT HISTORICAL DATA TO CSV
# =====================================================

@app.route("/export-india-market")
def export_india_market():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            return "Database connection failed.", 500

        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id,
                product_name,
                market,
                price,
                currency,
                unit,
                source,
                recorded_date,
                data_type
            FROM price_history
            WHERE market IN ('Delhi', 'Mumbai', 'Chennai', 'Kolkata')
              AND product_name IN ('Petrol', 'Diesel')
              AND source = 'PPAC via India Petroleum API'
              AND recorded_date IS NOT NULL
            ORDER BY recorded_date ASC, id ASC
        """)

        records = cursor.fetchall()

        if not records:
            return "No Indian market records available to export.", 404

        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)

        # CSV heading
        writer.writerow([
            "ID",
            "Fuel",
            "City",
            "Price",
            "Currency",
            "Unit",
            "Source",
            "Recorded Date",
            "Data Type"
        ])

        # Add historical records
        for item in records:

            try:
                price = float(item["price"])

                if not math.isfinite(price) or price <= 0:
                    continue

                recorded_date = item["recorded_date"]

                writer.writerow([
                    item["id"],
                    item["product_name"],
                    item["market"],
                    f"{price:.2f}",
                    item["currency"] or "INR",
                    item["unit"] or "litre",
                    item["source"] or "",
                    recorded_date.strftime("%d-%m-%Y"),
                    item["data_type"] or ""
                ])

            except (TypeError, ValueError, AttributeError):
                continue

        # Prepare downloadable CSV
        csv_data = output.getvalue()
        output.close()

        response = Response(
            csv_data,
            mimetype="text/csv; charset=utf-8"
        )

        response.headers["Content-Disposition"] = (
            "attachment; filename=PetroVision_India_Market.csv"
        )

        return response

    except Exception as e:

        app.logger.exception("Indian market CSV export error")

        return f"CSV Export Error: {repr(e)}", 500

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
# =====================================================
# GLOBAL MARKET - SECURE API INTEGRATION
# =====================================================


@app.route("/global-market")
def global_market():

    import math
    import requests

    from datetime import date, datetime

    connection = None
    cursor = None

    try:

        # =============================================
        # 1. DATABASE CONNECTION
        # =============================================

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("home"))

        cursor = connection.cursor(dictionary=True)

        # =============================================
        # 2. FETCH LATEST GLOBAL MARKET PRICES
        # =============================================

        cursor.execute("""
            SELECT
                p.product_name AS name,
                p.price,
                p.currency,
                p.unit,
                p.market,
                p.source,
                p.recorded_date AS updated,
                p.data_type,
                '—' AS price_change

            FROM price_history p

            WHERE p.market = 'Global'

            AND (
                (
                    p.product_name = 'Brent Crude Oil'
                    AND p.source = 'EIA API'
                    AND p.data_type = 'historical'
                )

                OR

                (
                    p.product_name = 'WTI Crude Oil'
                    AND p.source = 'EIA API'
                    AND p.data_type IN ('historical', 'live')
                )

                OR

                (
                    p.product_name = 'Dubai Crude Oil'
                    AND p.source = 'IMF via FRED'
                    AND p.data_type = 'historical'
                )

                OR

                (
                    p.product_name = 'Naphtha'
                    AND p.source = 'Demo Data'
                )
            )

            AND NOT EXISTS (
                SELECT 1

                FROM price_history newer

                WHERE newer.product_name = p.product_name
                AND newer.market = p.market
                AND newer.source = p.source

                AND (
                    newer.recorded_date > p.recorded_date

                    OR (
                        newer.recorded_date = p.recorded_date
                        AND newer.id > p.id
                    )
                )
            )

            ORDER BY p.recorded_date DESC, p.id DESC
        """)

        prices = cursor.fetchall()

        # =============================================
        # 3. FETCH LIVE WTI PRICE FROM EIA API
        # =============================================

        if EIA_API_KEY:

            api_url = "https://api.eia.gov/v2/seriesid/PET.RWTC.D"

            try:

                response = requests.get(
                    api_url,
                    params={"api_key": EIA_API_KEY},
                    timeout=15
                )

                response.raise_for_status()

                api_result = response.json()

                observations = (
                    api_result.get("response", {}).get("data", [])
                )

                if observations:

                    latest = observations[0]

                    raw_price = latest.get("value")
                    raw_date = latest.get("period")

                    if raw_price is not None and raw_date:

                        wti_price = float(raw_price)

                        if not math.isfinite(wti_price) or wti_price < 0:
                            raise ValueError("Invalid WTI price.")

                        if isinstance(raw_date, date):
                            wti_date = raw_date

                        else:
                            wti_date = date.fromisoformat(
                                str(raw_date)[:10]
                            )

                        live_wti = {
                            "name": "WTI Crude Oil",
                            "price": wti_price,
                            "currency": "USD",
                            "unit": "barrel",
                            "market": "Global",
                            "source": "EIA API",
                            "updated": wti_date,
                            "data_type": "live",
                            "price_change": "—"
                        }

                        prices = [
                            item for item in prices
                            if item["name"] != "WTI Crude Oil"
                        ]

                        prices.insert(0, live_wti)

            except Exception:

                app.logger.exception(
                    "Unable to retrieve live WTI price from EIA."
                )

        else:

            app.logger.warning(
                "EIA API key is not configured."
            )

        # =============================================
        # 4. FETCH HISTORICAL MARKET DATA
        # =============================================

        cursor.execute("""
            SELECT
                product_name,
                price,
                recorded_date,
                source

            FROM price_history

            WHERE market = 'Global'

            AND data_type = 'historical'

            AND (
                (
                    product_name = 'WTI Crude Oil'
                    AND source = 'EIA API'
                )

                OR

                (
                    product_name = 'Brent Crude Oil'
                    AND source = 'EIA API'
                )

                OR

                (
                    product_name = 'Dubai Crude Oil'
                    AND source = 'IMF via FRED'
                )
            )

            ORDER BY recorded_date ASC, id ASC
        """)

        history = cursor.fetchall()

        # =============================================
        # 5. VALIDATE HISTORICAL RECORDS
        # =============================================

        valid_history = []

        for item in history:

            try:

                if item["recorded_date"] is None:
                    continue

                historical_price = float(item["price"])

                if not math.isfinite(historical_price):
                    continue

                if historical_price < 0:
                    continue

                item["price"] = historical_price

                valid_history.append(item)

            except (ValueError, TypeError):
                continue

        history = valid_history

        # =============================================
        # 6. HISTORICAL DATA SUMMARY
        # =============================================

        history_dates = [
            item["recorded_date"]
            for item in history
        ]

        if history_dates:

            oldest_date = min(history_dates)
            latest_date = max(history_dates)

            history_summary = {
                "oldest_date": oldest_date.strftime("%d-%m-%Y"),
                "latest_date": latest_date.strftime("%d-%m-%Y"),
                "total_records": len(history)
            }

        else:

            history_summary = {
                "oldest_date": "N/A",
                "latest_date": "N/A",
                "total_records": 0
            }

        # =============================================
        # 7. PREPARE CHART DATA
        # =============================================

        wti_history = []
        brent_history = []
        dubai_history = []

        for item in history:

            recorded_date = item["recorded_date"]

            point = {
                "date": recorded_date.strftime("%d-%m-%Y"),
                "price": item["price"]
            }

            if item["product_name"] == "WTI Crude Oil":
                wti_history.append(point)

            elif item["product_name"] == "Brent Crude Oil":
                brent_history.append(point)

            elif item["product_name"] == "Dubai Crude Oil":
                dubai_history.append(point)

        wti_dates = [item["date"] for item in wti_history]
        wti_prices = [item["price"] for item in wti_history]

        brent_dates = [item["date"] for item in brent_history]
        brent_prices = [item["price"] for item in brent_history]

        dubai_dates = [item["date"] for item in dubai_history]
        dubai_prices = [item["price"] for item in dubai_history]

        # =============================================
        # 8. CALCULATE PRODUCT-WISE MARKET CHANGES
        # =============================================

        market_products = {
            "WTI Crude Oil": "EIA API",
            "Brent Crude Oil": "EIA API",
            "Dubai Crude Oil": "IMF via FRED",
            "Naphtha": "Demo Data"
        }

        market_changes = {}

        for product, source in market_products.items():

            if product == "Naphtha":

                cursor.execute("""
                    SELECT price, recorded_date

                    FROM price_history

                    WHERE product_name = %s
                    AND market = 'Global'
                    AND source = %s

                    ORDER BY recorded_date DESC, id DESC

                    LIMIT 2
                """, (product, source))

            else:

                cursor.execute("""
                    SELECT price, recorded_date

                    FROM price_history

                    WHERE product_name = %s
                    AND market = 'Global'
                    AND source = %s
                    AND data_type = 'historical'

                    ORDER BY recorded_date DESC, id DESC

                    LIMIT 2
                """, (product, source))

            records = cursor.fetchall()

            if len(records) == 2:

                try:

                    latest_price = float(records[0]["price"])
                    previous_price = float(records[1]["price"])

                    if not (
                        math.isfinite(latest_price)
                        and math.isfinite(previous_price)
                    ):
                        raise ValueError("Invalid market price.")

                    change = latest_price - previous_price

                    percentage = (
                        (change / previous_price) * 100
                        if previous_price != 0
                        else 0
                    )

                    if change > 0:
                        direction = "increasing"

                    elif change < 0:
                        direction = "decreasing"

                    else:
                        direction = "stable"

                    market_changes[product] = {
                        "change": round(change, 2),
                        "percentage": round(percentage, 2),
                        "direction": direction
                    }

                except (ValueError, TypeError, ZeroDivisionError):

                    market_changes[product] = {
                        "change": None,
                        "percentage": None,
                        "direction": "unavailable"
                    }

            else:

                market_changes[product] = {
                    "change": None,
                    "percentage": None,
                    "direction": "unavailable"
                }

        # =============================================
        # 9. MARKET SUMMARY
        # =============================================

        market_summary = {
            "total": len(prices),
            "increasing": 0,
            "decreasing": 0,
            "stable": 0
        }

        for change_data in market_changes.values():

            if change_data["change"] is None:
                continue

            if change_data["direction"] == "increasing":
                market_summary["increasing"] += 1

            elif change_data["direction"] == "decreasing":
                market_summary["decreasing"] += 1

            elif change_data["direction"] == "stable":
                market_summary["stable"] += 1

        # =============================================
        # 10. PRODUCT-WISE PRICE STATISTICS
        # =============================================

        product_statistics = {}

        product_history = {
            "WTI Crude Oil": wti_prices,
            "Brent Crude Oil": brent_prices,
            "Dubai Crude Oil": dubai_prices
        }

        for product, values in product_history.items():

            valid_values = [
                float(value)
                for value in values
                if value is not None
                and math.isfinite(float(value))
            ]

            if valid_values:

                product_statistics[product] = {
                    "highest": round(max(valid_values), 2),
                    "lowest": round(min(valid_values), 2),
                    "average": round(
                        sum(valid_values) / len(valid_values), 2
                    ),
                    "total": len(valid_values)
                }

            else:

                product_statistics[product] = {
                    "highest": None,
                    "lowest": None,
                    "average": None,
                    "total": 0
                }

        # =============================================
        # 11. RENDER GLOBAL MARKET PAGE
        # =============================================

        return render_template(
            "global_market.html",

            prices=prices,

            market_changes=market_changes,

            market_summary=market_summary,

            product_statistics=product_statistics,

            history_summary=history_summary,

            wti_dates=wti_dates,
            wti_prices=wti_prices,

            brent_dates=brent_dates,
            brent_prices=brent_prices,

            dubai_dates=dubai_dates,
            dubai_prices=dubai_prices
        )

    except Exception:

        app.logger.exception(
            "Global market page loading error."
        )

        flash(
            "Unable to load global market prices. Please try again.",
            "danger"
        )

        return redirect(url_for("home"))

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# =====================================================
# PRICE COMPARISON
# =====================================================

@app.route("/comparison")
def price_comparison():
    return render_template(
        "comparison.html",
        comparisons=comparisons,
        exchange_rate=exchange_rate
    )


# =====================================================
# MARKET ANALYSIS
# =====================================================

@app.route("/analysis")
def market_analysis():

    try:
        return render_template(
            "analysis.html",
            factors=factors,
            assessment=assessment
        )

    except Exception:

        app.logger.exception("Market analysis error")

        flash(
            "Unable to load market analysis.",
            "danger"
        )

        return redirect(url_for("home"))

# =====================================================
# HISTORICAL REPORTS
# =====================================================

@app.route("/reports")
def historical_reports():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("home"))

        cursor = connection.cursor(dictionary=True)

        # ---------------------------------------------
        # 1. FETCH HISTORICAL PRICE RECORDS
        # ---------------------------------------------

        cursor.execute("""
            SELECT
                product_name AS product,
                market,
                price,
                currency,
                unit,
                recorded_date AS date,
                data_type
            FROM price_history
            ORDER BY recorded_date DESC, id DESC
        """)

        history = cursor.fetchall()

        # ---------------------------------------------
        # 2. VALIDATE PRICE VALUES
        # ---------------------------------------------

        valid_prices = []

        for item in history:

            try:
                price = float(item["price"])

                if math.isfinite(price) and price >= 0:
                    valid_prices.append(price)

            except (TypeError, ValueError):
                continue

        # ---------------------------------------------
        # 3. CALCULATE HISTORICAL STATISTICS
        # ---------------------------------------------

        if valid_prices:

            highest = round(max(valid_prices), 2)

            lowest = round(min(valid_prices), 2)

            average = round(
                sum(valid_prices) / len(valid_prices),
                2
            )

        else:

            highest = 0
            lowest = 0
            average = 0

        # ---------------------------------------------
        # 4. DISPLAY HISTORICAL REPORTS
        # ---------------------------------------------

        return render_template(
            "reports.html",
            history=history,
            highest=highest,
            lowest=lowest,
            average=average
        )

    except Exception:

        app.logger.exception(
            "Historical reports error"
        )

        flash(
            "Unable to load historical reports.",
            "danger"
        )

        return redirect(url_for("home"))

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# =====================================================
# PRICE PREDICTION
# =====================================================




def predict_next_price(prices):

    # Validate input
    if not prices or len(prices) < 2:
        raise ValueError(
            "At least two historical prices are required."
        )

    validated_prices = []

    for price in prices:

        try:
            value = float(price)

            if not math.isfinite(value) or value < 0:
                continue

            validated_prices.append(value)

        except (TypeError, ValueError):
            continue

    if len(validated_prices) < 2:
        raise ValueError(
            "Not enough valid prices for prediction."
        )

    count = len(validated_prices)

    # Calculate linear regression
    x_values = list(range(count))

    x_mean = sum(x_values) / count
    y_mean = sum(validated_prices) / count

    numerator = sum(
        (x - x_mean) * (y - y_mean)
        for x, y in zip(x_values, validated_prices)
    )

    denominator = sum(
        (x - x_mean) ** 2
        for x in x_values
    )

    if denominator == 0:
        raise ValueError(
            "Unable to calculate prediction."
        )

    slope = numerator / denominator

    intercept = y_mean - slope * x_mean

    predicted_price = intercept + slope * count

    if not math.isfinite(predicted_price):
        raise ValueError(
            "Invalid prediction result."
        )

    return round(max(0, predicted_price), 2)


# =====================================================
# PRICE PREDICTION ROUTE
# =====================================================

@app.route("/prediction")
def prediction():

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        if connection is None:
            flash(
                "Database connection failed.",
                "danger"
            )
            return redirect(url_for("home"))

        cursor = connection.cursor(dictionary=True)

        # ---------------------------------------------
        # 1. FETCH PETROL HISTORICAL PRICES
        # ---------------------------------------------

        cursor.execute("""
            SELECT
                price,
                recorded_date
            FROM price_history
            WHERE product_name = %s
              AND market = %s
            ORDER BY recorded_date ASC, id ASC
        """, ("Petrol", "India"))

        records = cursor.fetchall()

        # ---------------------------------------------
        # 2. VALIDATE HISTORICAL DATA
        # ---------------------------------------------

        historical_prices = []
        historical_dates = []

        for row in records:

            if row["recorded_date"] is None:
                continue

            try:

                price = float(row["price"])

                if not math.isfinite(price) or price < 0:
                    continue

            except (TypeError, ValueError):
                continue

            historical_prices.append(price)

            historical_dates.append(
                row["recorded_date"].strftime("%d-%m-%Y")
            )

        # ---------------------------------------------
        # 3. CHECK HISTORICAL RECORDS
        # ---------------------------------------------

        if len(historical_prices) < 2:

            flash(
                "Not enough valid historical price records for prediction.",
                "warning"
            )

            return redirect(url_for("india_market"))

        # ---------------------------------------------
        # 4. CALCULATE CURRENT PRICE
        # ---------------------------------------------

        current_price = historical_prices[-1]

        # ---------------------------------------------
        # 5. GENERATE PREDICTION
        # ---------------------------------------------

        predicted_price = predict_next_price(
            historical_prices
        )

        # ---------------------------------------------
        # 6. CALCULATE PERCENTAGE CHANGE
        # ---------------------------------------------

        if current_price > 0:

            change_percent = (
                (predicted_price - current_price)
                / current_price
            ) * 100

        else:
            change_percent = 0

        change_percent = round(change_percent, 2)

        # ---------------------------------------------
        # 7. DETERMINE PRICE DIRECTION
        # ---------------------------------------------

        if predicted_price > current_price:
            prediction_direction = "increasing"

        elif predicted_price < current_price:
            prediction_direction = "decreasing"

        else:
            prediction_direction = "stable"

        # ---------------------------------------------
        # 8. DISPLAY PREDICTION
        # ---------------------------------------------

        return render_template(
            "prediction.html",
            historical_prices=historical_prices,
            historical_dates=historical_dates,
            current_price=current_price,
            predicted_price=predicted_price,
            change_percent=change_percent,
            prediction_direction=prediction_direction
        )

    except Exception:

        app.logger.exception(
            "Prediction error"
        )

        flash(
            "Unable to generate the price prediction.",
            "danger"
        )

        return redirect(url_for("home"))

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# DOWNLOAD REPORT
# =====================================================

@app.route("/download-report")
def download_report():

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Date",
        "Product",
        "Price (INR per litre)"
    ])

    for item in price_history:
        writer.writerow([
            item["date"],
            item["product"],
            item["price"]
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=petrovision_report.csv"
        }
    )


# =====================================================
# ADD PRICE - SECURE ADMIN ONLY
# =====================================================

@app.route("/add-price", methods=["GET", "POST"])
@login_required
def add_price():

    # ADMIN ACCESS CONTROL
    if session.get("user_role") != "admin":
        flash("Access denied. Admin permission required.", "danger")
        return redirect(url_for("home"))

    connection = None
    cursor = None

    try:

        # PROCESS POST REQUEST
        if request.method == "POST":

            product_name = request.form.get(
                "product_name", ""
            ).strip()

            market = request.form.get(
                "market", ""
            ).strip()

            raw_price = request.form.get(
                "price", ""
            ).strip()

            currency = request.form.get(
                "currency", ""
            ).strip()

            unit = request.form.get(
                "unit", ""
            ).strip()

            source = request.form.get(
                "source", ""
            ).strip()

            recorded_date = request.form.get(
                "recorded_date", ""
            ).strip()

            # REQUIRED FIELD VALIDATION
            if not all([
                product_name,
                market,
                raw_price,
                currency,
                unit,
                source,
                recorded_date
            ]):
                flash(
                    "Please fill in all price fields.",
                    "warning"
                )
                return redirect(url_for("add_price"))

            # PRICE VALIDATION
            try:
                price = Decimal(raw_price)

                if not price.is_finite() or price < 0:
                    raise ValueError("Invalid price")

            except (InvalidOperation, ValueError):
                flash(
                    "Please enter a valid non-negative price.",
                    "warning"
                )
                return redirect(url_for("add_price"))

            # DATE VALIDATION
            try:
                date.fromisoformat(recorded_date)

            except ValueError:
                flash(
                    "Please enter a valid recorded date.",
                    "warning"
                )
                return redirect(url_for("add_price"))

            # DATABASE CONNECTION
            connection = get_db_connection()

            if connection is None:
                flash(
                    "Database connection failed.",
                    "danger"
                )
                return redirect(url_for("add_price"))

            cursor = connection.cursor()

            # PARAMETERIZED SQL QUERY
            cursor.execute("""
                INSERT INTO price_history
                (
                    product_name,
                    market,
                    price,
                    currency,
                    unit,
                    source,
                    recorded_date,
                    data_type
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'demo')
            """, (
                product_name,
                market,
                price,
                currency,
                unit,
                source,
                recorded_date
            ))

            connection.commit()

            flash(
                "Price added successfully.",
                "success"
            )

            return redirect(
                url_for("historical_reports")
            )

        # GET REQUEST
        return render_template("add_price.html")

    except Exception:

        app.logger.exception(
            "Error while adding market price"
        )

        if connection and connection.is_connected():
            connection.rollback()

        flash(
            "Unable to save price. Please try again.",
            "danger"
        )

        return redirect(url_for("historical_reports"))

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
# =====================================================
# EIA API TEST
# =====================================================

@app.route("/eia-test")
def eia_test():

    if not EIA_API_KEY:
        return "EIA API key not found.", 503

    api_url = "https://api.eia.gov/v2/seriesid/PET.RWTC.D"

    try:
        response = requests.get(
            api_url,
            params={"api_key": EIA_API_KEY},
            timeout=20
        )

        response.raise_for_status()

        return jsonify(response.json())

    except requests.exceptions.RequestException:
        app.logger.exception("EIA API connection error")
        return jsonify({
            "error": "Unable to connect to EIA API."
        }), 502


# =====================================================
# REGISTER
# =====================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    # Redirect already logged-in users
    if session.get("user_id"):
        return redirect(url_for("home"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Validate required fields
        if not name or not email or not password:
            flash("Please fill in all required fields.", "warning")
            return redirect(url_for("register"))

        # Validate password length
        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "warning")
            return redirect(url_for("register"))

        # Confirm password
        if password != confirm_password:
            flash("Passwords do not match.", "warning")
            return redirect(url_for("register"))

        connection = None
        cursor = None

        try:

            connection = get_db_connection()

            if connection is None:
                raise Exception("Database connection failed.")

            cursor = connection.cursor(dictionary=True)

            # Check existing email
            cursor.execute(
                "SELECT id FROM users WHERE email = %s",
                (email,)
            )

            existing_user = cursor.fetchone()

            if existing_user:
                flash("This email is already registered.", "warning")
                return redirect(url_for("register"))

            # Hash password
            hashed_password = generate_password_hash(password)

            # Insert new user
            cursor.execute("""
                INSERT INTO users (name, email, password, role)
                VALUES (%s, %s, %s, 'user')
            """, (name, email, hashed_password))

            # Notify administrators
            cursor.execute("""
                SELECT id FROM users
                WHERE role = 'admin'
            """)

            admin_users = cursor.fetchall()

            for admin in admin_users:

                cursor.execute("""
                    INSERT INTO notifications
                    (user_id, title, message, notification_type)
                    VALUES (%s, %s, %s, %s)
                """, (
                    admin["id"],
                    "New User Registration",
                    f"A new user named {name} has registered on PetroVision.",
                    "registration"
                ))

            # Save transaction
            connection.commit()

            flash("Registration successful! Please login.", "success")

            return redirect(url_for("login"))

        except Exception:

            app.logger.exception("Registration error")

            if connection and connection.is_connected():
                connection.rollback()

            flash("Registration failed. Please try again.", "danger")

        finally:

            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template("register.html")


# =====================================================
# LOGIN
# =====================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    # Redirect already logged-in users
    if session.get("user_id"):
        return redirect(url_for("home"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = None
        cursor = None

        try:
            connection = get_db_connection()

            if connection is None:
                raise Exception("Database connection failed.")

            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                """
                SELECT id, name, email, password, role
                FROM users
                WHERE email = %s
                """,
                (email,)
            )

            user = cursor.fetchone()

            if user and check_password_hash(
                user["password"], password
            ):

                # Prevent session fixation
                session.clear()

                session["user_id"] = user["id"]
                session["user_name"] = user["name"]
                session["user_role"] = user["role"]

                flash("Login successful!", "success")

                return redirect(url_for("home"))

            flash("Invalid email or password.", "danger")

        except Exception:
            app.logger.exception("Login error")

            flash(
                "Unable to log in. Please try again.",
                "danger"
            )

        finally:

            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template("login.html")


# =====================================================
# LOGOUT
# =====================================================

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    flash("You have been logged out successfully.", "success")

    return redirect(url_for("login"))

# =====================================================
# ADMIN DASHBOARD
# =====================================================

@app.route("/admin")
@login_required
def admin_dashboard():

    if session.get("user_role") != "admin":
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("home"))

    search = request.args.get("search", "").strip()

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("home"))

        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS total FROM users")
        total_users = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM users
            WHERE role = 'admin'
        """)
        total_admins = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM users
            WHERE role = 'user'
        """)
        total_regular_users = cursor.fetchone()["total"]

        if search:
            cursor.execute("""
                SELECT id, name, email, role, created_at
                FROM users
                WHERE name LIKE %s OR email LIKE %s
                ORDER BY created_at DESC
            """, (f"%{search}%", f"%{search}%"))
        else:
            cursor.execute("""
                SELECT id, name, email, role, created_at
                FROM users
                ORDER BY created_at DESC
            """)

        users = cursor.fetchall()

        return render_template(
            "admin.html",
            total_users=total_users,
            total_admins=total_admins,
            total_regular_users=total_regular_users,
            users=users,
            search=search
        )

    except Exception:
        app.logger.exception("Admin dashboard error")
        flash("Unable to load admin dashboard.", "danger")
        return redirect(url_for("home"))

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# =====================================================
# CHANGE USER ROLE
# =====================================================

@app.route("/admin/change-role/<int:user_id>", methods=["POST"])
@login_required
def change_user_role(user_id):

    if session.get("user_role") != "admin":
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("home"))

    new_role = request.form.get("role", "").strip()

    if new_role not in ("admin", "user"):
        flash("Invalid role selected.", "warning")
        return redirect(url_for("admin_dashboard"))

    if user_id == session.get("user_id"):
        flash("You cannot change your own role.", "warning")
        return redirect(url_for("admin_dashboard"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("admin_dashboard"))

        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, role
            FROM users
            WHERE id = %s
            FOR UPDATE
        """, (user_id,))

        target_user = cursor.fetchone()

        if not target_user:
            flash("User not found.", "warning")
            return redirect(url_for("admin_dashboard"))

        if target_user["role"] == "admin" and new_role == "user":

            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM users
                WHERE role = 'admin'
            """)

            admin_count = cursor.fetchone()["total"]

            if admin_count <= 1:
                flash(
                    "You cannot remove the last administrator.",
                    "warning"
                )
                return redirect(url_for("admin_dashboard"))

        cursor.execute("""
            UPDATE users
            SET role = %s
            WHERE id = %s
        """, (new_role, user_id))

        connection.commit()

        flash("User role updated successfully.", "success")

    except Exception:
        app.logger.exception("Change role error")

        if connection and connection.is_connected():
            connection.rollback()

        flash("Unable to update user role.", "danger")

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return redirect(url_for("admin_dashboard"))


# =====================================================
# DELETE USER
# =====================================================

@app.route("/admin/delete-user/<int:user_id>", methods=["POST"])
@login_required
def delete_user(user_id):

    if session.get("user_role") != "admin":
        flash("Access denied. Admin privileges required.", "danger")
        return redirect(url_for("home"))

    if user_id == session.get("user_id"):
        flash("You cannot delete your own account.", "warning")
        return redirect(url_for("admin_dashboard"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("admin_dashboard"))

        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, role
            FROM users
            WHERE id = %s
            FOR UPDATE
        """, (user_id,))

        target_user = cursor.fetchone()

        if not target_user:
            flash("User not found.", "warning")
            return redirect(url_for("admin_dashboard"))

        if target_user["role"] == "admin":

            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM users
                WHERE role = 'admin'
            """)

            admin_count = cursor.fetchone()["total"]

            if admin_count <= 1:
                flash(
                    "You cannot delete the last administrator.",
                    "warning"
                )
                return redirect(url_for("admin_dashboard"))

        cursor.execute("""
            DELETE FROM users
            WHERE id = %s
        """, (user_id,))

        connection.commit()

        flash("User deleted successfully.", "success")

    except Exception:
        app.logger.exception("Delete user error")

        if connection and connection.is_connected():
            connection.rollback()

        flash("Unable to delete user.", "danger")

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return redirect(url_for("admin_dashboard"))

# =====================================================
# NOTIFICATIONS
# =====================================================

@app.route("/notifications")
@login_required
def notifications():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("home"))

        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, title, message, notification_type,
                   is_read, created_at
            FROM notifications
            WHERE user_id = %s
            ORDER BY created_at DESC
        """, (session["user_id"],))

        user_notifications = cursor.fetchall()

        cursor.execute("""
            SELECT COUNT(*) AS unread_count
            FROM notifications
            WHERE user_id = %s AND is_read = FALSE
        """, (session["user_id"],))

        unread_count = cursor.fetchone()["unread_count"]

        return render_template(
            "notifications.html",
            notifications=user_notifications,
            unread_count=unread_count
        )

    except Exception:
        app.logger.exception("Notification loading error")
        flash("Unable to load notifications.", "danger")
        return redirect(url_for("home"))

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# =====================================================
# MARK NOTIFICATION AS READ
# =====================================================

@app.route("/notifications/read/<int:notification_id>", methods=["POST"])
@login_required
def mark_notification_read(notification_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("notifications"))

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE notifications
            SET is_read = TRUE
            WHERE id = %s AND user_id = %s
        """, (notification_id, session["user_id"]))

        connection.commit()

        if cursor.rowcount == 0:
            flash("Notification not found.", "warning")
        else:
            flash("Notification marked as read.", "success")

    except Exception:
        app.logger.exception("Mark notification error")

        if connection and connection.is_connected():
            connection.rollback()

        flash("Unable to update notification.", "danger")

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return redirect(url_for("notifications"))


# =====================================================
# DELETE NOTIFICATION
# =====================================================

@app.route("/notifications/delete/<int:notification_id>", methods=["POST"])
@login_required
def delete_notification(notification_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "danger")
            return redirect(url_for("notifications"))

        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM notifications
            WHERE id = %s AND user_id = %s
        """, (notification_id, session["user_id"]))

        connection.commit()

        if cursor.rowcount == 0:
            flash("Notification not found.", "warning")
        else:
            flash("Notification deleted successfully.", "success")

    except Exception:
        app.logger.exception("Delete notification error")

        if connection and connection.is_connected():
            connection.rollback()

        flash("Unable to delete notification.", "danger")

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return redirect(url_for("notifications"))

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )









