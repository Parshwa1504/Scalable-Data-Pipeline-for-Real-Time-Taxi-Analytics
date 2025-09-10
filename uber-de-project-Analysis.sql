  -- Top 10 Pickup location based on the number of trips : 
  
  Select 
    b.pickup_location_id,
    COUNT(a.trip_distance_id)  
  From 
    uber-analytics-469416.uber_data_engineering_project.fact_table as a
  JOIN 
    uber-analytics-469416.uber_data_engineering_project.pickup_location_dim as b
  ON 
    a.pickup_location_id = b.pickup_location_id
  GROUP BY 1
  ORDER BY 2 DESC
  limit 10 ;

  -- Total number of trips by passenger count : 

  Select 
    b.passenger_count ,
    COUNT(a.trip_distance_id) 
  From 
    uber-analytics-469416.uber_data_engineering_project.fact_table as a
  JOIN 
    uber-analytics-469416.uber_data_engineering_project.passenger_count_dim as b
  ON 
    a.passenger_count_id = b.passenger_count_id
  GROUP BY 1
  ORDER BY 2 desc ;  

  -- The average fare amount by hour of the day : 
  Select 
    * 
  FROM
  (Select 
    b.pick_hour ,
    ROUND(AVG(a.fare_amount),2) as pick_hour_avg 
  From 
    uber-analytics-469416.uber_data_engineering_project.fact_table as a
  JOIN 
    uber-analytics-469416.uber_data_engineering_project.datetime_dim as b
  ON 
    a.datetime_id = b.datetime_id
  GROUP BY 1) as pickup RIGHT JOIN
  (Select 
    b.drop_hour ,
    ROUND(AVG(a.fare_amount),2) as drop_hour_avg 
  From 
    uber-analytics-469416.uber_data_engineering_project.fact_table as a
  JOIN 
    uber-analytics-469416.uber_data_engineering_project.datetime_dim as b
  ON 
    a.datetime_id = b.datetime_id
  GROUP BY 1
  ORDER BY 1) as dropoff ON pickup.pick_hour = dropoff.drop_hour
  ORDER BY dropoff.drop_hour
  ;  
