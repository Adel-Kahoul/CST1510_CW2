from pathlib import Path
import pandas as pd
import requests

URL = "https://disease.sh/v3/covid-19/countries"
PARAMS = {}
RECORDS_KEY = None
RENAME = {}
KEEP = ["country", "continent", "cases", "deaths", "population"]   
MUST_HAVE = ["cases", "continent"]

RAW_FILE = Path(__file__).resolve().parent / "DATA" / "raw.csv"


def get_data(URL=URL, PARAMS=PARAMS):
    try:
        response = requests.get(URL, params=PARAMS)
        print(response.status_code)
        response.raise_for_status()
        response_json = response.json()
        return response_json
    except requests.RequestException as e:
        print(f"Error fetching: {e}")
        return None


def make_table(data, RECORDS_KEY):
    records = data[RECORDS_KEY] if RECORDS_KEY else data
    df = pd.json_normalize(records, sep="_")
    return df


def tidy_data(df):
    table = df
    table = table.rename(columns=RENAME)
    table = table[KEEP]
    table = table.replace("", pd.NA)
    table = table.dropna(subset=MUST_HAVE)
    return table

def save_data(df, file_path=RAW_FILE):
    file_path.parent.mkdir(exist_ok=True)
    df.to_csv(file_path, index=False)
    print('Saved data to', file_path)


if __name__ == "__main__":
    data = get_data(URL, PARAMS)
    if data:
        table = make_table(data, RECORDS_KEY)
        tidy = tidy_data(table)
        save_data(tidy)
        