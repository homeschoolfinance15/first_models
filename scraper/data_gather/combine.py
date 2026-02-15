#!/usr/bin/env python3
"""
Dataset Combination Script
Combines housing prices, city demographics, economic data, and industry/tax information
into a single comprehensive dataset.
"""

import pandas as pd
import sys
from pathlib import Path


def load_datasets(data_dir):
    """Load all four datasets from the specified directory."""
    print("Loading datasets...")
    
    # Load housing prices data
    housing = pd.read_excel(Path(data_dir) / 'housing_prices.xlsx')
    print(f"✓ Loaded housing_prices.xlsx: {housing.shape[0]} rows, {housing.shape[1]} columns")
    
    # Load city data results
    city_data = pd.read_csv(Path(data_dir) / 'city_data_results.csv')
    print(f"✓ Loaded city_data_results.csv: {city_data.shape[0]} rows, {city_data.shape[1]} columns")
    
    # Load city data test results
    city_data2 = pd.read_csv(Path(data_dir) / 'citydata_test_results2.csv')
    print(f"✓ Loaded citydata_test_results2.csv: {city_data2.shape[0]} rows, {city_data2.shape[1]} columns")
    
    # Load census industry and tax rates
    census = pd.read_excel(Path(data_dir) / 'census_industry_tax_rates.xlsx')
    print(f"✓ Loaded census_industry_tax_rates.xlsx: {census.shape[0]} rows, {census.shape[1]} columns")
    
    return housing, city_data, city_data2, census


def standardize_columns(df, city_col='City', state_col='State'):
    """Standardize city and state column names and create merge key."""
    # Rename columns to standard format if needed
    df = df.rename(columns={
        city_col: 'City',
        state_col: 'State',
        'city': 'City',
        'state': 'State'
    })
    
    # Strip whitespace and create merge key
    df['City'] = df['City'].astype(str).str.strip()
    df['State'] = df['State'].astype(str).str.strip()
    df['city_state_key'] = df['City'] + '_' + df['State']
    
    return df


def merge_datasets(housing, city_data, city_data2, census):
    """Merge all datasets into a single comprehensive dataset."""
    print("\nMerging datasets...")
    
    # Standardize all datasets
    housing = standardize_columns(housing)
    city_data = standardize_columns(city_data)
    city_data2 = standardize_columns(city_data2)
    census = standardize_columns(census)
    
    # Start with housing prices as the base
    merged = housing.copy()
    print(f"Base dataset (housing): {merged.shape}")
    
    # Merge with city_data (geography and demographics)
    merged = merged.merge(
        city_data[['city_state_key', 'Region', 'Population', 'Distance to Nearest Metro (miles)', 
                   'Nearest Metro', 'City Type', 'Latitude', 'Longitude']],
        on='city_state_key',
        how='left',
        suffixes=('', '_city_data')
    )
    print(f"After merging city_data: {merged.shape}")
    
    # Merge with city_data2 (economic and demographic details)
    # Rename population column to avoid conflict
    city_data2_cols = city_data2.columns.tolist()
    city_data2_cols = [col for col in city_data2_cols if col not in ['City', 'State', 'city_state_key', 'population', 'url']]
    city_data2_rename = {col: col for col in city_data2_cols}
    
    merged = merged.merge(
        city_data2[['city_state_key'] + city_data2_cols],
        on='city_state_key',
        how='left',
        suffixes=('', '_city_data2')
    )
    print(f"After merging citydata_test_results2: {merged.shape}")
    
    # Merge with census (industry composition and tax rates)
    census_cols = [col for col in census.columns if col not in ['City', 'State', 'city_state_key']]
    merged = merged.merge(
        census[['city_state_key'] + census_cols],
        on='city_state_key',
        how='left',
        suffixes=('', '_census')
    )
    print(f"After merging census_industry_tax_rates: {merged.shape}")
    
    # Drop the merge key
    merged = merged.drop(columns=['city_state_key'])
    
    return merged


def generate_summary(df):
    """Generate a summary of the combined dataset."""
    print("\n" + "="*80)
    print("COMBINED DATASET SUMMARY")
    print("="*80)
    
    print(f"\nTotal rows: {df.shape[0]}")
    print(f"Total columns: {df.shape[1]}")
    
    print("\n--- Column Groups ---")
    
    # Categorize columns
    location_cols = ['City', 'State', 'Region', 'Latitude', 'Longitude']
    housing_cols = ['Median Home Value ($)', 'Price per Sq Ft ($)', 'Price/SqFt Source', 'Data Date']
    demographic_cols = ['Population', 'median_age', 'population_density', 'population_per_sq_mi', 
                        'land_area_sq_mi', 'area_classification']
    economic_cols = ['median_income', 'unemployment_rate', 'college_ed_rate', 'avg_commute_time']
    metro_cols = ['Distance to Nearest Metro (miles)', 'Nearest Metro', 'City Type']
    industry_cols = [col for col in df.columns if col not in location_cols + housing_cols + 
                     demographic_cols + economic_cols + metro_cols and col != 'error']
    
    print(f"\nLocation & Geography: {len([c for c in location_cols if c in df.columns])} columns")
    print(f"Housing & Real Estate: {len([c for c in housing_cols if c in df.columns])} columns")
    print(f"Demographics: {len([c for c in demographic_cols if c in df.columns])} columns")
    print(f"Economic Indicators: {len([c for c in economic_cols if c in df.columns])} columns")
    print(f"Metro Proximity: {len([c for c in metro_cols if c in df.columns])} columns")
    print(f"Industry Composition: {len([c for c in industry_cols if c in df.columns])} columns")
    
    print("\n--- Data Completeness ---")
    missing_summary = df.isnull().sum()
    missing_summary = missing_summary[missing_summary > 0].sort_values(ascending=False)
    
    if len(missing_summary) > 0:
        print(f"\nColumns with missing values:")
        for col, missing_count in missing_summary.head(10).items():
            pct = (missing_count / len(df)) * 100
            print(f"  {col}: {missing_count} ({pct:.1f}%)")
        if len(missing_summary) > 10:
            print(f"  ... and {len(missing_summary) - 10} more columns")
    else:
        print("\nNo missing values detected!")
    
    print("\n--- Sample Data ---")
    print(df.head(3).to_string())
    
    return df


def save_combined_dataset(df, output_path, output_format='csv'):
    """Save the combined dataset to file."""
    output_path = Path(output_path)
    print(f"\nSaving combined dataset to {output_path}...")
    
    if output_format == 'csv':
        df.to_csv(output_path, index=False)
    elif output_format == 'xlsx':
        df.to_excel(output_path, index=False, engine='openpyxl')
    elif output_format == 'both':
        csv_path = output_path.with_suffix('.csv')
        xlsx_path = output_path.with_suffix('.xlsx')
        df.to_csv(csv_path, index=False)
        df.to_excel(xlsx_path, index=False, engine='openpyxl')
        print(f"✓ Saved as CSV: {csv_path}")
        print(f"✓ Saved as Excel: {xlsx_path}")
        return
    
    print(f"✓ Dataset saved successfully!")


def main():
    """Main execution function."""
    # Configuration: input files from uploads folder, output to project root
    project_root = Path(__file__).resolve().parent.parent.parent
    data_dir = project_root / 'uploads'
    output_path = project_root / 'comprehensive_dataset.csv'
    
    try:
        # Load all datasets
        housing, city_data, city_data2, census = load_datasets(data_dir)
        
        # Merge datasets
        combined_df = merge_datasets(housing, city_data, city_data2, census)
        
        # Generate summary
        combined_df = generate_summary(combined_df)
        
        # Save combined dataset
        save_combined_dataset(combined_df, output_path, output_format='csv')
        
        # Also save as Excel
        save_combined_dataset(combined_df, output_path.with_suffix('.xlsx'), output_format='xlsx')
        
        print("\n" + "="*80)
        print("✓ DATASET COMBINATION COMPLETE!")
        print("="*80)
        
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()