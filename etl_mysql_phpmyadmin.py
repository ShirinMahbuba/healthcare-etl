# etl_mysql_phpmyadmin.py
# Install: pip install pandas sqlalchemy pymysql

import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime

# === CONFIG ===
CSV_PATH = "D:/airflow-healthcare-etl/healthcare_dataset.csv"
DB_USER = 'root'                     
DB_PASS = ''                         
DB_HOST = 'localhost'
DB_PORT = '3306'
DB_NAME = 'healthdb'

# Connection string
DB_URL = f'mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

def extract():
    print(f"[{datetime.now()}] Extracting...")
    df = pd.read_csv(CSV_PATH)
    print(f"Extracted {len(df)} rows")
    return df

def transform(df):
    print(f"[{datetime.now()}] Transforming...")
    df = df.dropna(subset=['Age', 'Billing Amount'])
    
    df['Date of Admission'] = pd.to_datetime(df['Date of Admission'], errors='coerce')
    df['Discharge Date'] = pd.to_datetime(df['Discharge Date'], errors='coerce')
    df['Length_of_Stay'] = (df['Discharge Date'] - df['Date of Admission']).dt.days
    
    df['Age_Group'] = pd.cut(df['Age'], bins=[0, 18, 35, 60, 100], labels=['Child', 'Young', 'Adult', 'Senior'])
    
    # Quality check
    if (df['Length_of_Stay'] < 0).any():
        print("WARNING: Negative Length_of_Stay found!")
    
    print(f"Transformed rows: {len(df)}")
    return df

def load(df):
    print(f"[{datetime.now()}] Loading to MySQL...")
    try:
        engine = create_engine(DB_URL)
        df.to_sql('healthcare_transformed', engine, if_exists='replace', index=False)
        print(f"Loaded {len(df)} rows to table 'healthcare_transformed'")
    except Exception as e:
        print(f"Error: {e}")
        df.to_csv('transformed_healthcare.csv', index=False)
        print("Fallback: Saved to CSV")

def run_etl():
    print("="*50)
    print(f"ETL Started: {datetime.now()}")
    df = extract()
    df_transformed = transform(df)
    load(df_transformed)
    print("ETL Done!")

if __name__ == "__main__":
    run_etl()