from pathlib import Path

import pandas as pd
import requests


URL = "https://api.github.com/orgs/python/repos"    
PARAMS = {"per_page":100}
RECORDS_KEY = None                # the key that holds the list of records (None if the reply is already a list)

RENAME = {}                       # ugly column name -> short column name
KEEP = ["name", "language", "stargazers_count", "forks_count", "open_issues_count", "size", "created_at"]                       # the columns you want, e.g. ["country", "continent", "cases"]
MUST_HAVE = ["language"]                    # drop any row that is empty in these columns

RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"

# ---- The functions ----------------------------------------------------------
class DataFetcher:
    """Get data from an API, turns it into a table, cleans and saves it as a CSV"""
    def __init__(self, url, params=None, keep=None, must_have=None, rename=None, records_key=None):
        self.url =url
        self.params = params or {}
        self.keep = keep                   # the columns we want to keep
        self.must_have= must_have or []    # rows empty in these columns are dropped
        self.rename = rename or {}         # ugly columns name -> short column name
        self.records_key = records_key     # the key that holds the list(None if the reply is already a list)
        self.data= None                    # the JSON reply from the API
        self.table= None                   # the pandas table

    def get_data(self):
        """Ask the API for data. Returns the JSON reply, or None if something went wrong."""
        try:
            response = requests.get(self.url, params=self.params, timeout=15)
            response.raise_for_status()          # turns 404, 500 ... into an error
            self.data = response.json()
        except requests.RequestException as error:
            print("Could not get the data:", error)
            self.data = None
        return self.data
    def make_table(self):
        """Turn the JSON reply into a pandas table."""
        records = self.data[self.records_key] if self.records_key else self.data
        self.table = pd.json_normalize(records, sep="_")
        return self.table  
    
    def tidy_data(self):
        """Rename, keep and clean the columns."""
        df = self.table.rename(columns=self.rename)
        if self.keep:
            df= df [[c for c in self.keep if c in df.columns]]
        must_have = [c for c in self.must_have if c in df.columns]
        self.table = df.dropna(subset=must_have)
        return self.table
    
    def save_data(self, path):
        """Save the table as a CSV file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        self.table.to_csv(path, index=False)
        print(f"Saved {len(self.table)} rows to {path}")

    def run(self, path):
        """Do all the steps. Returns True if it worked"""
        if self.get_data() is None:
            return False
        self.make_table()
        self.tidy_data()
        self.save_data(path)
        return True

if __name__ == "__main__":
   fetcher = DataFetcher(URL, PARAMS, keep=KEEP, must_have=MUST_HAVE, rename=RENAME, records_key=RECORDS_KEY)
   fetcher.run(RAW_FILE)