"""
Download all prices once and save them to data/ as a backup snapshot.

Run this on your laptop, then commit the data/ folder to GitHub:
    python fetch_data.py
    git add data && git commit -m "Update data snapshot" && git push

The app uses live Yahoo Finance data first and falls back to this snapshot,
so it still runs in the viva even if Yahoo Finance is slow or blocked.
"""
import os

from utils.data import PRICES_CSV, SNAPSHOT_STOCKS, download_live, load_snapshot, save_snapshot
from utils.research_data import refresh_research_data

if __name__ == "__main__":
    close, volume = download_live(SNAPSHOT_STOCKS)     # default stocks + the four project banks
    # Yahoo sometimes misses a series on a given day (e.g. USD/INR): keep the saved history for anything the new
    # download lacks, instead of dropping it from the backup. Fresh numbers always win where both exist.
    if os.path.exists(PRICES_CSV):
        old_c, old_v = load_snapshot()
        close = close.combine_first(old_c)[sorted(set(close.columns) | set(old_c.columns))]
        volume = volume.combine_first(old_v)[sorted(set(volume.columns) | set(old_v.columns))]
    save_snapshot(close, volume)
    print(f"Saved {close.shape[0]} days × {close.shape[1]} series "
          f"({close.index.min():%d-%b-%Y} → {close.index.max():%d-%b-%Y}) to data/")
    print(close.tail(3).round(2))

    # Fama-French factors (IIM Ahmedabad) and India's rates and inflation (FRED); failures keep the saved files
    refresh_research_data()
