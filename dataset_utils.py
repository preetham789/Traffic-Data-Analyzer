from pathlib import Path

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "date",
    "day",
    "hour",
    "location",
    "vehicle_count",
    "average_speed",
}


def create_sample_dataset(path="data/traffic_flow_sample.csv", rows=168):
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(42)
    timestamps = pd.date_range("2026-01-01 00:00:00", periods=rows, freq="h")
    locations = np.array(["Main Road", "City Center", "Highway Exit", "School Zone"])

    data = []
    for ts in timestamps:
        commute_boost = 80 if ts.hour in (8, 9, 17, 18) else 0
        weekend_drop = -25 if ts.day_name() in ("Saturday", "Sunday") else 0
        base_count = 120 + commute_boost + weekend_drop + rng.integers(-25, 36)
        vehicle_count = int(max(25, base_count))
        speed = round(float(max(12, 58 - (vehicle_count / 7) + rng.normal(0, 3))), 2)
        data.append(
            {
                "date": ts.date().isoformat(),
                "day": ts.day_name(),
                "hour": int(ts.hour),
                "location": str(rng.choice(locations)),
                "vehicle_count": vehicle_count,
                "average_speed": speed,
            }
        )

    df = pd.DataFrame(data)
    df.to_csv(output, index=False)
    return output


def create_complex_dataset(path="data/traffic_flow_complex.csv", rows=720):
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(84)
    timestamps = pd.date_range("2026-02-01 00:00:00", periods=rows, freq="h")
    road_profiles = {
        "Ring Road North": ("Arterial", 4, 190, 58),
        "Market Junction": ("Commercial", 3, 165, 42),
        "Airport Link": ("Expressway", 6, 240, 72),
        "Tech Park Gate": ("Business", 4, 175, 48),
        "Residential Avenue": ("Residential", 2, 95, 36),
        "University Circle": ("Institutional", 3, 135, 38),
    }
    weather_options = np.array(["Clear", "Cloudy", "Rain", "Heavy Rain", "Fog"])
    weather_probabilities = np.array([0.48, 0.25, 0.16, 0.06, 0.05])
    directions = np.array(["Northbound", "Southbound", "Eastbound", "Westbound"])

    data = []
    for index, ts in enumerate(timestamps, start=1):
        location = str(rng.choice(list(road_profiles.keys())))
        road_type, lane_count, base_count, speed_limit = road_profiles[location]
        weather = str(rng.choice(weather_options, p=weather_probabilities))
        direction = str(rng.choice(directions))

        is_weekend = ts.day_name() in ("Saturday", "Sunday")
        morning_peak = ts.hour in (7, 8, 9)
        evening_peak = ts.hour in (17, 18, 19)
        night_window = ts.hour in (0, 1, 2, 3, 4, 5)
        public_event = bool(rng.random() < 0.07 and ts.hour in range(16, 23))
        incident_reported = bool(rng.random() < 0.045)
        construction_zone = bool(rng.random() < 0.08)

        rush_boost = 125 if morning_peak or evening_peak else 0
        direction_boost = 35 if (morning_peak and direction in ("Northbound", "Eastbound")) else 0
        direction_boost += 35 if (evening_peak and direction in ("Southbound", "Westbound")) else 0
        weekend_adjustment = -45 if is_weekend else 0
        night_adjustment = -85 if night_window else 0
        event_boost = 90 if public_event else 0
        weather_volume_boost = {"Clear": 0, "Cloudy": 6, "Rain": 18, "Heavy Rain": 28, "Fog": 12}[weather]

        vehicle_count = int(
            max(
                30,
                base_count
                + rush_boost
                + direction_boost
                + weekend_adjustment
                + night_adjustment
                + event_boost
                + weather_volume_boost
                + rng.normal(0, 24),
            )
        )

        rainfall_mm = {
            "Clear": 0,
            "Cloudy": round(float(rng.uniform(0, 1.5)), 2),
            "Rain": round(float(rng.uniform(2, 12)), 2),
            "Heavy Rain": round(float(rng.uniform(14, 32)), 2),
            "Fog": round(float(rng.uniform(0, 2)), 2),
        }[weather]
        weather_delay = {"Clear": 0, "Cloudy": 2, "Rain": 6, "Heavy Rain": 13, "Fog": 9}[weather]
        incident_delay = 16 if incident_reported else 0
        construction_delay = 8 if construction_zone else 0

        average_speed = round(
            float(
                max(
                    8,
                    speed_limit
                    - (vehicle_count / (lane_count * 9))
                    - weather_delay
                    - incident_delay
                    - construction_delay
                    + rng.normal(0, 3),
                )
            ),
            2,
        )
        congestion_index = round(
            float(
                np.clip(
                    (vehicle_count / (lane_count * 95)) * 52
                    + weather_delay * 1.6
                    + incident_delay * 1.2
                    + construction_delay
                    + (10 if public_event else 0),
                    0,
                    100,
                )
            ),
            2,
        )
        occupancy_percent = round(float(np.clip(congestion_index + rng.normal(4, 7), 5, 100)), 2)
        travel_time_minutes = round(float(max(4, 18 + congestion_index / 5 + rng.normal(0, 2.5))), 2)
        signal_cycle_seconds = int(np.clip(60 + vehicle_count / (lane_count * 6), 60, 150))

        data.append(
            {
                "record_id": index,
                "sensor_id": f"SEN-{1000 + (index % 36):04d}",
                "date": ts.date().isoformat(),
                "day": ts.day_name(),
                "hour": int(ts.hour),
                "location": location,
                "road_type": road_type,
                "direction": direction,
                "lane_count": lane_count,
                "vehicle_count": vehicle_count,
                "average_speed": average_speed,
                "weather": weather,
                "temperature_c": round(float(rng.uniform(18, 38)), 2),
                "rainfall_mm": rainfall_mm,
                "signal_cycle_seconds": signal_cycle_seconds,
                "incident_reported": int(incident_reported),
                "construction_zone": int(construction_zone),
                "public_event": int(public_event),
                "occupancy_percent": occupancy_percent,
                "travel_time_minutes": travel_time_minutes,
                "congestion_index": congestion_index,
            }
        )

    df = pd.DataFrame(data)
    df.to_csv(output, index=False)
    return output


def load_traffic_csv(path):
    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS.difference(df.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    if len(df) < 100:
        raise ValueError("Dataset must contain at least 100 rows.")

    df["date"] = pd.to_datetime(df["date"])
    df["hour"] = pd.to_numeric(df["hour"], errors="coerce")
    df["vehicle_count"] = pd.to_numeric(df["vehicle_count"], errors="coerce")
    df["average_speed"] = pd.to_numeric(df["average_speed"], errors="coerce")
    df = df.dropna(subset=["date", "hour", "vehicle_count", "average_speed"])
    df["hour"] = df["hour"].astype(int)
    df["vehicle_count"] = df["vehicle_count"].astype(int)
    df["week"] = df["date"].dt.isocalendar().week.astype(int)
    return df


def calculate_metrics(df):
    hourly = df.groupby("hour", as_index=False)["vehicle_count"].sum()
    peak_row = hourly.loc[hourly["vehicle_count"].idxmax()]
    weekly = df.groupby("week", as_index=False)["vehicle_count"].sum()
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    daily = df.groupby("day", as_index=False)["vehicle_count"].sum()
    daily["day"] = pd.Categorical(daily["day"], categories=day_order, ordered=True)
    daily = daily.sort_values("day")
    location = (
        df.groupby("location", as_index=False)["vehicle_count"]
        .sum()
        .sort_values("vehicle_count", ascending=False)
    )
    speed_by_hour = df.groupby("hour", as_index=False)["average_speed"].mean()

    weather = None
    if "weather" in df.columns:
        weather = (
            df.groupby("weather", as_index=False)["vehicle_count"]
            .sum()
            .sort_values("vehicle_count", ascending=False)
        )

    congestion_by_hour = None
    if "congestion_index" in df.columns:
        congestion_by_hour = df.groupby("hour", as_index=False)["congestion_index"].mean()

    road_type = None
    if "road_type" in df.columns:
        road_type = (
            df.groupby("road_type", as_index=False)["vehicle_count"]
            .sum()
            .sort_values("vehicle_count", ascending=False)
        )

    avg_speed_by_location = (
        df.groupby("location", as_index=False)["average_speed"]
        .mean()
        .sort_values("average_speed", ascending=True)
    )

    return {
        "peak_hour": int(peak_row["hour"]),
        "peak_count": int(peak_row["vehicle_count"]),
        "average_count": round(float(df["vehicle_count"].mean()), 2),
        "total_count": int(df["vehicle_count"].sum()),
        "weekly": weekly,
        "hourly": hourly,
        "daily": daily,
        "location": location,
        "speed_by_hour": speed_by_hour,
        "weather": weather,
        "congestion_by_hour": congestion_by_hour,
        "road_type": road_type,
        "avg_speed_by_location": avg_speed_by_location,
    }
