"""Generate realistic weather, crop price, and farmer survey datasets."""

import csv
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

REGIONS = [
    {
        "region": "Vidarbha (MH)",
        "rainfall_mm": 510,
        "normal_rainfall_mm": 880,
        "max_temp_c": 43.5,
        "heatwave_days": 19,
        "drought_index": 0.78,
        "flood_risk": 0.12,
        "soil_moisture_pct": 21.0,
        "crops": ["Cotton", "Soybean", "Tur (Pigeon Pea)"],
    },
    {
        "region": "Marathwada (MH)",
        "rainfall_mm": 430,
        "normal_rainfall_mm": 780,
        "max_temp_c": 42.8,
        "heatwave_days": 16,
        "drought_index": 0.81,
        "flood_risk": 0.10,
        "soil_moisture_pct": 19.5,
        "crops": ["Cotton", "Soybean", "Sugarcane"],
    },
    {
        "region": "Bundelkhand (UP/MP)",
        "rainfall_mm": 490,
        "normal_rainfall_mm": 840,
        "max_temp_c": 44.2,
        "heatwave_days": 22,
        "drought_index": 0.76,
        "flood_risk": 0.15,
        "soil_moisture_pct": 20.0,
        "crops": ["Wheat", "Tur (Pigeon Pea)", "Mustard"],
    },
    {
        "region": "Malwa Plateau (MP)",
        "rainfall_mm": 790,
        "normal_rainfall_mm": 910,
        "max_temp_c": 40.5,
        "heatwave_days": 10,
        "drought_index": 0.34,
        "flood_risk": 0.25,
        "soil_moisture_pct": 42.0,
        "crops": ["Soybean", "Wheat", "Onion"],
    },
    {
        "region": "Punjab Plains (PB)",
        "rainfall_mm": 540,
        "normal_rainfall_mm": 640,
        "max_temp_c": 43.0,
        "heatwave_days": 15,
        "drought_index": 0.28,
        "flood_risk": 0.22,
        "soil_moisture_pct": 54.0,
        "crops": ["Wheat", "Paddy (Rice)", "Cotton"],
    },
    {
        "region": "Cauvery Delta (TN)",
        "rainfall_mm": 620,
        "normal_rainfall_mm": 920,
        "max_temp_c": 38.5,
        "heatwave_days": 8,
        "drought_index": 0.56,
        "flood_risk": 0.30,
        "soil_moisture_pct": 33.0,
        "crops": ["Paddy (Rice)", "Sugarcane", "Groundnut"],
    },
    {
        "region": "Telangana Deccan (TS)",
        "rainfall_mm": 610,
        "normal_rainfall_mm": 820,
        "max_temp_c": 42.1,
        "heatwave_days": 14,
        "drought_index": 0.52,
        "flood_risk": 0.20,
        "soil_moisture_pct": 31.0,
        "crops": ["Cotton", "Paddy (Rice)", "Chilli"],
    },
    {
        "region": "Coastal Odisha (OD)",
        "rainfall_mm": 1540,
        "normal_rainfall_mm": 1180,
        "max_temp_c": 37.2,
        "heatwave_days": 6,
        "drought_index": 0.14,
        "flood_risk": 0.84,
        "soil_moisture_pct": 78.0,
        "crops": ["Paddy (Rice)", "Groundnut", "Tur (Pigeon Pea)"],
    },
]

CROP_PRICES = [
    ("Cotton", 7121, 5680, 0.72, "Weak"),
    ("Soybean", 4892, 4050, 0.65, "Declining"),
    ("Wheat", 2275, 2190, 0.28, "Stable"),
    ("Paddy (Rice)", 2300, 2140, 0.32, "Stable"),
    ("Tur (Pigeon Pea)", 7550, 7420, 0.38, "Steady"),
    ("Sugarcane", 340, 315, 0.30, "Delayed Payment"),
    ("Onion", 2100, 1290, 0.88, "Volatile Crash"),
    ("Mustard", 5650, 5210, 0.41, "Moderate"),
    ("Groundnut", 6783, 6010, 0.48, "Soft"),
    ("Chilli", 14500, 10800, 0.76, "Declining"),
]

FIRST_NAMES = [
    "Ramesh", "Suresh", "Lakshmi", "Kavita", "Mahesh", "Govind", "Savita", "Rajesh",
    "Anitha", "Harpreet", "Gurpreet", "Balwinder", "Prakash", "Meena", "Dinesh", "Kamala",
    "Subhash", "Nirmala", "Venkatesh", "Padma", "Arjun", "Rekha", "Kishan", "Shanti",
    "Babu", "Manoj", "Geeta", "Satish", "Usha", "Devendra",
]
LAST_NAMES = [
    "Patil", "Deshmukh", "Reddy", "Kaur", "Singh", "Verma", "Yadav", "Murugan",
    "Naidu", "Mohanty", "Patel", "Chauhan", "Jadhav", "Rao", "Sharma", "Gowda",
]

SURVEY_NOTES_HIGH = [
    "Unable to meet fertilizer and borewell debt payments after rain failed.",
    "Crop withered during flowering; local mandi offered far below MSP.",
    "Heavy unseasonal waterlogging damaged standing harvest; no insurance payout yet.",
    "Borrowed from informal lender after consecutive yield drops; high household stress.",
    "Input costs doubled while market rate fell; worried about next sowing season.",
]
SURVEY_NOTES_MOD = [
    "Yield lower than last year due to heat spells; managing through cooperative credit.",
    "Input prices increased; waiting for MSP procurement slot to open.",
    "Partial rain deficit affected second crop; seeking irrigation subsidy.",
]
SURVEY_NOTES_LOW = [
    "Adequate irrigation and timely MSP sale kept income stable.",
    "Enrolled in crop insurance and diversified with pulses; manageable season.",
    "Good soil moisture and stable market price this cycle.",
]


def generate() -> None:
    rng = random.Random(42)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Weather dataset
    weather_rows = []
    for r in REGIONS:
        deficit_pct = round(
            ((r["normal_rainfall_mm"] - r["rainfall_mm"]) / r["normal_rainfall_mm"]) * 100, 1
        )
        weather_rows.append({
            "region": r["region"],
            "season": "Kharif-Rabi 2026",
            "rainfall_mm": r["rainfall_mm"],
            "normal_rainfall_mm": r["normal_rainfall_mm"],
            "rainfall_deficit_pct": deficit_pct,
            "max_temp_c": r["max_temp_c"],
            "heatwave_days": r["heatwave_days"],
            "drought_index": r["drought_index"],
            "flood_risk_score": r["flood_risk"],
            "soil_moisture_pct": r["soil_moisture_pct"],
        })

    with open(DATA_DIR / "weather_data.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(weather_rows[0].keys()))
        writer.writeheader()
        writer.writerows(weather_rows)

    # 2. Crop prices dataset
    price_rows = []
    for crop, msp, base_mandi, vol, trend in CROP_PRICES:
        for r in REGIONS:
            if crop in r["crops"]:
                jitter = rng.uniform(-0.04, 0.04)
                mandi = round(base_mandi * (1 + jitter))
                drop_pct = round(((msp - mandi) / msp) * 100, 1)
                price_rows.append({
                    "crop": crop,
                    "region": r["region"],
                    "msp_per_quintal": msp,
                    "mandi_price_per_quintal": mandi,
                    "price_drop_pct": drop_pct,
                    "price_volatility_idx": round(min(1.0, max(0.1, vol + rng.uniform(-0.05, 0.05))), 2),
                    "demand_trend": trend,
                })

    with open(DATA_DIR / "crop_prices.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(price_rows[0].keys()))
        writer.writeheader()
        writer.writerows(price_rows)

    weather_by_region = {row["region"]: row for row in weather_rows}
    price_lookup = {(row["crop"], row["region"]): row for row in price_rows}

    # 3. Farmer survey dataset (160 records)
    farmer_rows = []
    for idx in range(1, 161):
        reg = rng.choice(REGIONS)
        region_name = reg["region"]
        crop = rng.choice(reg["crops"])
        w = weather_by_region[region_name]
        p = price_lookup[(crop, region_name)]

        farm_size = round(rng.uniform(0.8, 12.0), 1)
        irrigation = rng.choices(
            ["Rainfed", "Borewell", "Canal/Drip"], weights=[0.48, 0.32, 0.20]
        )[0]
        dependents = rng.randint(2, 8)
        insured = rng.choices([0, 1], weights=[0.55, 0.45])[0]

        # Correlate crop loss with weather vulnerability & irrigation
        rainfed_mult = 1.25 if irrigation == "Rainfed" else (0.95 if irrigation == "Borewell" else 0.72)
        climate_hazard = max(abs(w["rainfall_deficit_pct"]) / 100.0, w["flood_risk_score"], w["drought_index"])
        crop_loss_pct = round(
            min(92.0, max(2.0, (climate_hazard * 52.0 * rainfed_mult) + rng.gauss(0, 11.0))),
            1,
        )

        input_cost_spike_pct = round(min(60.0, max(4.0, rng.gauss(22.0, 9.0))), 1)
        debt_to_income = round(
            min(3.5, max(0.1, 0.45 + (crop_loss_pct / 55.0) + (max(0, p["price_drop_pct"]) / 35.0) + rng.gauss(0, 0.32))),
            2,
        )
        annual_income_inr = round(max(35000, farm_size * rng.uniform(24000, 48000) * (1 - crop_loss_pct / 130.0)))
        outstanding_loan_inr = round(annual_income_inr * debt_to_income)

        # Latent distress probability based on economic + climate factors
        climate_signal = (
            0.025 * max(0.0, w["rainfall_deficit_pct"])
            + 1.6 * w["drought_index"]
            + 1.4 * w["flood_risk_score"]
            + 0.04 * w["heatwave_days"]
            + (0.55 if irrigation == "Rainfed" else 0.0)
        )
        econ_signal = (
            1.45 * debt_to_income
            + 0.045 * max(0.0, p["price_drop_pct"])
            + 0.03 * input_cost_spike_pct
            + 0.038 * crop_loss_pct
            + (0.55 if insured == 0 else -0.35)
        )
        logit = -4.2 + 0.52 * climate_signal + 0.58 * econ_signal + rng.gauss(0, 0.35)
        prob = 1.0 / (1.0 + math.exp(-logit))
        distress_label = 1 if prob >= 0.52 else 0

        if prob >= 0.72:
            note = rng.choice(SURVEY_NOTES_HIGH)
        elif prob >= 0.45:
            note = rng.choice(SURVEY_NOTES_MOD)
        else:
            note = rng.choice(SURVEY_NOTES_LOW)

        farmer_rows.append({
            "farmer_id": f"F{100 + idx}",
            "name": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
            "region": region_name,
            "primary_crop": crop,
            "farm_size_acres": farm_size,
            "irrigation_type": irrigation,
            "dependents": dependents,
            "insurance_enrolled": insured,
            "crop_loss_pct": crop_loss_pct,
            "input_cost_spike_pct": input_cost_spike_pct,
            "outstanding_loan_inr": outstanding_loan_inr,
            "debt_to_income_ratio": debt_to_income,
            "survey_note": note,
            "distress_label": distress_label,
        })

    with open(DATA_DIR / "farmers_survey.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(farmer_rows[0].keys()))
        writer.writeheader()
        writer.writerows(farmer_rows)

    high_count = sum(r["distress_label"] for r in farmer_rows)
    print(f"Generated {len(weather_rows)} weather rows, {len(price_rows)} price rows, {len(farmer_rows)} farmer rows ({high_count} distressed).")


if __name__ == "__main__":
    generate()
