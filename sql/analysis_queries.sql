-- Analytical SQL Queries for Wind Farm A SCADA Data (SQLite)
-- Extracted from notebooks/01_data_preparation/Data.ipynb & 5_Key_Insights

-- Q1. Normal vs. Anomaly event counts
SELECT event_label, COUNT(*) AS total_events
FROM events
GROUP BY event_label;

-- Q2. Event count by description
SELECT event_description, COUNT(*) AS total_events
FROM events
GROUP BY event_description
ORDER BY total_events DESC;

-- Q3. Readings breakdown by operational status
SELECT
    s.status_type_id,
    st.status_name,
    COUNT(*) AS total_readings,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM scada_readings), 2) AS pct_of_total
FROM scada_readings s
INNER JOIN status_types st ON s.status_type_id = st.status_type_id
GROUP BY s.status_type_id, st.status_name
ORDER BY total_readings DESC;

-- Q4. Per-turbine performance during Normal operation
SELECT
    asset_id,
    COUNT(*) AS normal_readings,
    ROUND(AVG(wind_speed), 2)   AS avg_wind_speed,
    ROUND(MIN(wind_speed), 2)   AS min_wind_speed,
    ROUND(MAX(wind_speed), 2)   AS max_wind_speed,
    ROUND(AVG(power_output), 2) AS avg_power,
    ROUND(MAX(power_output), 2) AS max_power
FROM scada_readings
WHERE status_type_id = 0
GROUP BY asset_id
ORDER BY avg_power DESC;

-- Q5. Asset-level gearbox temperature & power rankings (using View)
SELECT *
FROM v_turbine_performance
ORDER BY avg_gearbox_temp DESC;

-- Q6. Turbines hotter than the fleet average gearbox temperature (Subquery)
SELECT asset_id, avg_gearbox_temp, avg_power_output
FROM v_turbine_performance
WHERE avg_gearbox_temp > (SELECT AVG(gearbox_temp) FROM scada_readings)
ORDER BY avg_gearbox_temp DESC;

-- Q7. Average power output by operating status (LEFT JOIN)
SELECT
    st.status_name,
    COUNT(s.id) AS total_readings,
    ROUND(AVG(s.power_output), 2) AS avg_power_output,
    ROUND(AVG(s.gearbox_temp), 2) AS avg_gearbox_temp
FROM status_types st
LEFT JOIN scada_readings s ON st.status_type_id = s.status_type_id
GROUP BY st.status_name
ORDER BY avg_power_output ASC;

-- Q8. Average temperatures: Normal vs. Anomaly events
SELECT
    e.event_label,
    COUNT(*) AS total_readings,
    ROUND(AVG(s.ambient_temp), 2)                  AS avg_ambient_temp,
    ROUND(AVG(s.nacelle_temp), 2)                  AS avg_nacelle_temp,
    ROUND(AVG(s.gearbox_temp), 2)                  AS avg_gearbox_temp,
    ROUND(AVG(s.gearbox_temp - s.ambient_temp), 2) AS avg_temp_diff
FROM scada_readings s
INNER JOIN events e ON s.event_id = e.event_id
GROUP BY e.event_label;

-- Q9. Events ranked by highest average gearbox temperature (using View)
SELECT *
FROM v_event_thermal_summary
ORDER BY avg_gearbox_temp DESC;

-- Q10. Power & gearbox temperature by wind speed band
SELECT
    CASE
        WHEN wind_speed < 4 THEN 'Low Wind (<4 m/s)'
        WHEN wind_speed BETWEEN 4 AND 10 THEN 'Medium Wind (4-10 m/s)'
        ELSE 'High Wind (>10 m/s)'
    END AS wind_band,
    COUNT(*) AS total_readings,
    ROUND(AVG(power_output), 2) AS avg_power,
    ROUND(AVG(gearbox_temp), 2) AS avg_gearbox_temp
FROM scada_readings
GROUP BY wind_band
ORDER BY avg_power DESC;

-- Q11. High gearbox temperature alerts (> 60 C, using View)
SELECT *
FROM v_high_gearbox_temp_alerts
ORDER BY high_temp_readings DESC;

-- Q12. Monthly wind speed, power output, and gearbox temperature trend
SELECT
    strftime('%Y-%m', time_stamp) AS reading_month,
    COUNT(*) AS total_readings,
    ROUND(AVG(wind_speed), 2)   AS avg_wind_speed,
    ROUND(AVG(power_output), 2) AS avg_power,
    ROUND(AVG(gearbox_temp), 2) AS avg_gearbox_temp
FROM scada_readings
GROUP BY reading_month
ORDER BY reading_month;
