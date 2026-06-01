#!/usr/bin/env python3
"""
Monitor data collection progress - shows real-time stats.
"""

import json
from pathlib import Path
import sys

DATA_DIR = Path(__file__).parent.parent / 'data' / 'processed'
PROGRESS_FILE = DATA_DIR / 'collection_progress.json'

def main():
    if not PROGRESS_FILE.exists():
        print("❌ No progress file found yet")
        sys.exit(1)
    
    with open(PROGRESS_FILE) as f:
        progress = json.load(f)
    
    completed = progress.get('completed', [])
    stats = progress.get('stats', {})
    
    total = 711  # Total training set size
    n_completed = len(completed)
    
    print("=" * 60)
    print(f"COLLECTION PROGRESS: {n_completed}/{total} objects")
    print("=" * 60)
    print()
    
    print(f"ANTARES: {len(progress.get('antares', {}))} objects  "
          f"({stats.get('antares_success', 0)} successes)")
    print(f"Lasair:  {len(progress.get('lasair', {}))} objects  "
          f"({stats.get('lasair_success', 0)} successes)")
    print(f"ALeRCE:  {len(progress.get('alerce', {}))} objects  "
          f"({stats.get('alerce_success', 0)} successes)")
    print(f"Fink:    {len(progress.get('fink', {}))} objects  "
          f"({stats.get('fink_success', 0)} successes)")
    print()
    
    # Show sample of collected data
    if progress.get('antares'):
        print("Sample ANTARES data:")
        sample_id = list(progress['antares'].keys())[0]
        sample = progress['antares'][sample_id]
        print(f"  {sample_id}: {sample.get('num_alerts', 0)} alerts, "
              f"tags={sample.get('tags', [])}")
        print()
    
    if progress.get('lasair'):
        print("Sample Lasair data:")
        sample_id = list(progress['lasair'].keys())[0]
        sample = progress['lasair'][sample_id]
        print(f"  {sample_id}: ext_tde={sample.get('ext_tde', 0)}, "
              f"ext_SLSN={sample.get('ext_SLSN', 0)}")
        print()
    
    if progress.get('alerce'):
        print("Sample ALeRCE data:")
        sample_id = list(progress['alerce'].keys())[0]
        sample = progress['alerce'][sample_id]
        n_probs = len([k for k in sample.keys() if k.startswith('alerce_')])
        print(f"  {sample_id}: {n_probs} probabilities")
        print()
    
    if progress.get('fink'):
        print("Sample Fink data:")
        sample_id = list(progress['fink'].keys())[0]
        sample = progress['fink'][sample_id]
        print(f"  {sample_id}: class={sample.get('fink_class', 'N/A')}")
        print()
    
    # Completion estimate
    if n_completed > 0:
        import time
        # Estimate ~1s per object
        remaining = total - n_completed
        eta_seconds = remaining * 1
        eta_minutes = eta_seconds / 60
        print(f"Estimated time remaining: ~{eta_minutes:.0f} minutes")
        print()
    
    # Check backup files
    print("Backup files:")
    for name in ['antares', 'lasair', 'alerce', 'fink']:
        file_path = DATA_DIR / f'{name}_data.json'
        if file_path.exists():
            size_kb = file_path.stat().st_size / 1024
            print(f"  ✅ {name}_data.json ({size_kb:.1f} KB)")
        else:
            print(f"  ❌ {name}_data.json (not created yet)")
    
    print()
    print("Last 5 completed objects:")
    for ztf_id in completed[-5:]:
        print(f"  - {ztf_id}")

if __name__ == '__main__':
    main()
