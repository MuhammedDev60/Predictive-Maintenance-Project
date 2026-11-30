**Data Cleaning & Preparation (`Data.ipynb`)**
   - **Data Loading:** Combines all 22 Wind Farm A event files (`1,196,747` rows) with event info and feature descriptions
   - **Missing Values (Nulls):** Checked all SCADA sensor columns (`0` nulls found) and `events.csv` (`11` nulls in `event_description` for normal events, filled with `"Normal"` instead of dropping those rows)
   - **Duplicates & Formatting:** Checked for duplicate rows (`0` found), renamed raw sensor columns (`wind_speed_3_avg` -> `wind_speed`, `sensor_0_avg` -> `ambient_temp`, `sensor_1_avg` -> `wind_direction`, `sensor_11_avg` -> `gearbox_temp`, `sensor_43_avg` -> `nacelle_temp`, `sensor_50` -> `power_output`), and converted timestamp columns to `datetime`
   - **Outlier Clipping (IQR):** Clipped extreme values in `wind_speed` and `power_output` using the `1.5 × IQR` rule instead of deleting rows — this keeps the full time series intact while preventing extreme sensor spikes from skewing analysis and linear models
   - **Outputs:** Exports cleaned CSVs (`scada_clean.csv`, `events_clean.csv`, `features_clean.csv`, `dic.csv`) to `data/processed/` and loads the tables into `wind_turbine.sqlite` for SQL queries

**Feature Engineering, Encoding & Scaling (`Feature_Encoding_Scaling.ipynb`)**
   - **Feature Engineering:** Extracts `hour` and `month` from `time_stamp`, and calculates `temp_diff` (`gearbox_temp - ambient_temp`)
   - **Encoding:** One-hot encodes `status_type_id` (`drop_first=True`) and label-encodes `train_test`
   - **Scaling:** Applies `StandardScaler` to continuous telemetry features (`wind_speed`, `ambient_temp`, `gearbox_temp`, `nacelle_temp`, `power_output`, `temp_diff`)
   - Exports the final ML-ready dataset (`1,196,747 × 17`) to `data/processed/scada_final.csv`
