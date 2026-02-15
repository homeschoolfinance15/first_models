import numpy as np
import pandas as pd

# 1. Create a dictionary with the Waco data
new_city_json = {
    'Population': 144820,
    'Land Area (sq mi)': 91.0,
    'Population Density (per sq mi)': 1591.3,
    'Distance to Nearest Major Metro (miles)': 0,
    'median_income': 52770,
    'unemployment_rate': 4.1,
    'median_age': 28.8,
    'college_ed_rate': 28.8,
    'Price per Sq Ft ($)': 164.0,
    'Agriculture/Mining': 0.009,
    'Construction': 0.059,
    'Manufacturing': 0.113,
    'Wholesale Trade': 0.021,
    'Retail Trade': 0.131,
    'Transportation/Utilities': 0.034,
    'Information': 0.016,
    'Finance/Real Estate': 0.063,
    'Professional Services': 0.074,
    'Education/Health': 0.272,
    'Arts/Entertainment': 0.116,
    'Other Services': 0.054,
    'Public Administration': 0.038,
    'Region_Northeast': 0,
    'Region_South': 1,    # South
    'Region_West': 0,
    'Urban/Suburban/Rural_Suburban': 0,
    'Urban/Suburban/Rural_Urban': 1    # Urban
}

# 2. Convert to DataFrame and align columns to match your training features (X)
new_city_df = pd.DataFrame([new_city_json])[X.columns]

# 3. Scale the new data using the same scaler from your training
new_city_scaled = scaler.transform(new_city_df)

# 4. Run the prediction
prediction = model.predict(new_city_scaled)[0]

print(f"--- NEW PREDICTION ---")
print(f"The model predicts the house price is: ${prediction:,.2f}")







# 1. Define the new city data
new_city_json = {
    'Population (2024 Est.)': 147522,
    'Land Area (sq mi)': 49.1,
    'Population Density (per sq mi)': 3004.4,
    'Distance to Nearest Major Metro ()': 14,
    'median_income': 67333,
    'unemployment_rate': 4.1,
    'median_age': 34.1,
    'college_ed_rate': 21.0,
    'Price per Sq Ft ($)': 162.0,
    'Agriculture/Mining': 0.005,
    'Construction': 0.097,
    'Manufacturing': 0.081,
    'Wholesale Trade': 0.031,
    'Retail Trade': 0.117,
    'Transportation/Utilities': 0.069,
    'Information': 0.022,
    'Finance/Real Estate': 0.075,
    'Professional Services': 0.099,
    'Education/Health': 0.217,
    'Arts/Entertainment': 0.093,
    'Other Services': 0.060,
    'Public Administration': 0.034,
    'Region_Northeast': 0,
    'Region_South': 1,    # South
    'Region_West': 0,
    'Urban/Suburban/Rural_Suburban': 1,    # Suburban
    'Urban/Suburban/Rural_Urban': 0
}

# 2. Convert to DataFrame and align columns
new_city_df = pd.DataFrame([new_city_json])[X.columns]

# 3. Scale the data
new_city_scaled = scaler.transform(new_city_df)

# 4. Run prediction
prediction = model.predict(new_city_scaled)[0]

print(f"--- SUBURBAN SOUTH PREDICTION ---")
print(f"The model predicts the house price is: ${prediction:,.2f}")



# 1. Find the NYC row (Population > 8 million)
nyc_data = df_encoded[df_encoded['Population'] > 8000000].iloc[[0]]

# 2. Separate the target
actual_nyc_price = nyc_data['Median Home Value ($)'].values[0]
nyc_features = nyc_data.drop(columns=['Median Home Value ($)'])

# 3. Scale and Predict
nyc_scaled = scaler.transform(nyc_features)
predicted_nyc_price = model.predict(nyc_scaled)[0]

print(f"Actual NYC Price: ${actual_nyc_price:,.2f}")
print(f"Predicted NYC Price: ${predicted_nyc_price:,.2f}")
