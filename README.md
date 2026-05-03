# Traffic Data Analyzer

A Python 3 Tkinter desktop project for analyzing traffic flow data with Pandas, NumPy, Matplotlib, CSV files, and MySQL user authentication.

## Features

- Loading screen with database initialization
- MySQL database and tables created automatically
- Registration screen saved into the `users` table
- Login based on registered username and password
- Dashboard with CSV upload and CSV download
- CSV validation with required columns and minimum 100 rows
- Peak hour identification
- Average vehicle count
- Weekly comparison
- Multiple charts for hourly traffic, weekly totals, day-wise counts, location comparison, speed trends, and congestion insights

## Setup

1. Install dependencies:

```powershell
pip install -r requirements.txt
```

2. Start MySQL locally.

3. Set credentials if your MySQL user is not `root` with an empty password:

```powershell
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="your_password"
$env:MYSQL_HOST="localhost"
$env:MYSQL_DATABASE="traffic_data_analyzer"
```

4. Run the app:

```powershell
python app.py
```

The app creates the `traffic_data_analyzer` database and required tables on launch.

## Dataset

The included generators create:

- `data/traffic_flow_sample.csv` with 168 rows
- `data/traffic_flow_complex.csv` with 720 rows

The complex dataset includes additional columns for road type, direction, lane count, weather, rainfall, signal cycle, incidents, construction zones, public events, occupancy, travel time, and congestion index.

Required CSV columns:

- `date`
- `day`
- `hour`
- `location`
- `vehicle_count`
- `average_speed`
