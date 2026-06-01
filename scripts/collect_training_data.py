#!/usr/bin/env python3
"""
Collect training data from all brokers for labeled ZTF objects.

Queries:
  - ANTARES: 156 features + anomaly score + tags
  - Lasair: ext_tde/ext_SLSN membership + lightcurve stats
  - ALeRCE: TDE + SLSN probabilities
  - Fink: SLSN candidate flag + SNN scores

Enhanced with:
  - Save after every object (no data loss)
  - Individual source backup files
  - Timestamps for each query
  - Better error diagnostics
"""

import json
import time
import urllib.request
import urllib.parse
from pathlib import Path
from datetime import datetime

# Paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / 'data'
TRAINING_SET = DATA_DIR / 'raw' / 'training_set.json'
OUTPUT_DIR = DATA_DIR / 'processed'
OUTPUT_DIR.mkdir(exist_ok=True)

# Load Lasair token
env_file = BASE_DIR / '.env'
LASAIR_TOKEN = None
if env_file.exists():
    with open(env_file) as f:
        for line in f:
            if '=' in line and 'LASAIR_TOKEN' in line:
                LASAIR_TOKEN = line.split('=', 1)[1].strip()
                break

# Progress tracking - main file
PROGRESS_FILE = OUTPUT_DIR / 'collection_progress.json'

# Individual source backup files
ANTARES_FILE = OUTPUT_DIR / 'antares_data.json'
LASAIR_FILE = OUTPUT_DIR / 'lasair_data.json'
ALERCE_FILE = OUTPUT_DIR / 'alerce_data.json'
FINK_FILE = OUTPUT_DIR / 'fink_data.json'


def load_progress():
    """Load progress from last run."""
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE) as f:
            return json.load(f)
    return {
        'completed': [],
        'antares': {},
        'lasair': {},
        'alerce': {},
        'fink': {},
        'stats': {'antares_success': 0, 'lasair_success': 0, 'alerce_success': 0, 'fink_success': 0}
    }


def save_progress(progress):
    """Save current progress to main file."""
    with open(PROGRESS_FILE, 'w') as f:
        json.dump(progress, f, indent=2)


def save_source_backup(source_name, data):
    """Save individual source data as backup."""
    file_map = {
        'antares': ANTARES_FILE,
        'lasair': LASAIR_FILE,
        'alerce': ALERCE_FILE,
        'fink': FINK_FILE
    }
    
    if source_name in file_map:
        with open(file_map[source_name], 'w') as f:
            json.dump(data, f, indent=2)


def query_antares(ztf_id, max_retries=2):
    """Query ANTARES for a ZTF object using Elasticsearch API."""
    query = {
        "query": {
            "bool": {
                "filter": {
                    "term": {"properties.ztf_object_id": ztf_id}
                }
            }
        }
    }
    
    params = urllib.parse.urlencode({
        "sort": "-properties.newest_alert_observation_time",
        "elasticsearch_query[locus_listing]": json.dumps(query)
    })
    
    url = f"https://api.antares.noirlab.edu/v1/loci?{params}"
    
    for attempt in range(max_retries):
        try:
            req = urllib.request.Request(
                url,
                headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"}
            )
            with urllib.request.urlopen(req, timeout=20) as response:
                data = json.loads(response.read())
                
                if data.get('count', 0) == 0:
                    return None
                
                locus = data['results'][0]
                antares_id = locus['locus_id']
                
                # Get alerts for this locus (limited sample)
                alerts_url = f"https://api.antares.noirlab.edu/v1/loci/{antares_id}/alerts/?page_size=100"
                req2 = urllib.request.Request(alerts_url, headers={"Accept": "application/json"})
                
                with urllib.request.urlopen(req2, timeout=20) as r2:
                    alerts_data = json.loads(r2.read())
                
                return {
                    'antares_id': antares_id,
                    'ztf_id': ztf_id,
                    'tags': locus.get('tags', []),
                    'ra': locus['properties'].get('ra'),
                    'dec': locus['properties'].get('dec'),
                    'num_alerts': alerts_data.get('count', 0),
                    'properties': locus.get('properties', {}),
                    'catalog_objects': locus.get('catalog_objects', []),
                    'timestamp': datetime.utcnow().isoformat()
                }
                
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if attempt == max_retries - 1:
                print(f"  ⚠️  ANTARES HTTP {e.code}: {e.reason}", flush=True)
                return None
            time.sleep(1)
        except Exception as e:
            if attempt == max_retries - 1:
                print(f"  ⚠️  ANTARES {type(e).__name__}", flush=True)
                return None
            time.sleep(1)
    
    return None


def query_lasair_object(ztf_id, token):
    """Query Lasair for a single object (individual endpoint)."""
    if not token:
        return None
    
    try:
        url = f"https://lasair-ztf.lsst.ac.uk/api/objects/{ztf_id}/?token={token}"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        
        with urllib.request.urlopen(req, timeout=20) as response:
            data = json.loads(response.read())
            return {
                'ztf_id': ztf_id,
                'objectId': data.get('objectId'),
                'ra': data.get('ramean'),
                'dec': data.get('decmean'),
                'gmag': data.get('gmag'),
                'rmag': data.get('rmag'),
                'gmagmean': data.get('gmagmean'),
                'rmagmean': data.get('rmagmean'),
                'gmagstd': data.get('gmagstd'),
                'rmagstd': data.get('rmagstd'),
                'ext_tde': data.get('ext_tde', 0),
                'ext_SLSN': data.get('ext_SLSN', 0),
                'timestamp': datetime.utcnow().isoformat()
            }
            
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None  # Object not in Lasair
        print(f"  ⚠️  Lasair HTTP {e.code}", flush=True)
        return None
    except Exception as e:
        print(f"  ⚠️  Lasair {type(e).__name__}", flush=True)
        return None


def query_alerce(ztf_id):
    """Query ALeRCE for classifier probabilities."""
    try:
        url = f"https://api.alerce.online/ztf/v1/objects/{ztf_id}/probabilities"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        
        with urllib.request.urlopen(req, timeout=20) as response:
            data = json.loads(response.read())
            
            # Handle both dict and list responses
            if isinstance(data, list):
                if not data:
                    return None
                data = {'probabilities': data}
            
            # Extract relevant probabilities
            result = {'ztf_id': ztf_id, 'timestamp': datetime.utcnow().isoformat()}
            for classifier in data.get('probabilities', []):
                classifier_name = classifier.get('classifier_name', 'unknown')
                for prob in classifier.get('probabilities', []):
                    key = f"alerce_{classifier_name}_{prob['class_name']}"
                    result[key] = prob['probability']
            
            return result if len(result) > 2 else None  # More than just ztf_id and timestamp
            
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        print(f"  ⚠️  ALeRCE HTTP {e.code}", flush=True)
        return None
    except Exception as e:
        print(f"  ⚠️  ALeRCE {type(e).__name__}", flush=True)
        return None


def query_fink(ztf_id):
    """Query Fink for classification."""
    try:
        url = f"https://fink-portal.org/api/v1/objects"
        params = urllib.parse.urlencode({
            'objectId': ztf_id,
            'output-format': 'json'
        })
        
        req = urllib.request.Request(
            f"{url}?{params}",
            headers={"Accept": "application/json"}
        )
        
        with urllib.request.urlopen(req, timeout=10) as response:  # Shorter timeout for Fink
            data = json.loads(response.read())
            
            if not data:
                return None
            
            # Get latest alert
            latest = data[0] if isinstance(data, list) else data
            
            return {
                'ztf_id': ztf_id,
                'fink_class': latest.get('v:classification'),
                'fink_snn_sn_vs_all': latest.get('d:snn_sn_vs_all'),
                'fink_snn_snia_vs_nonia': latest.get('d:snn_snia_vs_nonia'),
                'fink_rf_snia_vs_nonia': latest.get('d:rf_snia_vs_nonia'),
                'fink_mulens': latest.get('d:mulens_class_1'),
                'timestamp': datetime.utcnow().isoformat()
            }
            
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        print(f"  ⚠️  Fink HTTP {e.code}", flush=True)
        return None
    except Exception as e:
        print(f"  ⚠️  Fink {type(e).__name__}", flush=True)
        return None


def main():
    """Main data collection loop."""
    print("=" * 80, flush=True)
    print("TRAINING DATA COLLECTION (Enhanced - saves after every object)", flush=True)
    print("=" * 80, flush=True)
    
    # Load training set
    print(f"\nLoading training set from {TRAINING_SET}...", flush=True)
    with open(TRAINING_SET) as f:
        training_set = json.load(f)
    
    print(f"Training set: {len(training_set)} objects", flush=True)
    
    # Load progress
    progress = load_progress()
    completed = set(progress['completed'])
    
    if completed:
        print(f"Resuming: {len(completed)} already processed", flush=True)
        stats = progress.get('stats', {})
        print(f"  Success so far: ANTARES={stats.get('antares_success', 0)}, "
              f"Lasair={stats.get('lasair_success', 0)}, "
              f"ALeRCE={stats.get('alerce_success', 0)}, "
              f"Fink={stats.get('fink_success', 0)}", flush=True)
    
    # Get remaining objects
    remaining = [obj for obj in training_set if obj['ztf_id'] not in completed]
    print(f"Remaining: {len(remaining)} objects\n", flush=True)
    
    if not remaining:
        print("✅ All objects already processed!", flush=True)
        return
    
    # Process each object
    for i, obj in enumerate(remaining, 1):
        ztf_id = obj['ztf_id']
        label = obj['type']
        
        print(f"[{i}/{len(remaining)}] {ztf_id} ({label})", flush=True)
        
        # ANTARES
        if ztf_id not in progress['antares']:
            antares_data = query_antares(ztf_id)
            if antares_data:
                progress['antares'][ztf_id] = antares_data
                progress['stats']['antares_success'] += 1
                save_source_backup('antares', progress['antares'])  # Immediate backup
                print(f"  ✅ ANTARES: {antares_data['num_alerts']} alerts, tags={antares_data['tags']}", flush=True)
            time.sleep(0.15)
        
        # Lasair
        if ztf_id not in progress['lasair']:
            lasair_data = query_lasair_object(ztf_id, LASAIR_TOKEN)
            if lasair_data:
                progress['lasair'][ztf_id] = lasair_data
                progress['stats']['lasair_success'] += 1
                save_source_backup('lasair', progress['lasair'])  # Immediate backup
                ext_tde = lasair_data.get('ext_tde', 0)
                ext_slsn = lasair_data.get('ext_SLSN', 0)
                print(f"  ✅ Lasair: ext_tde={ext_tde}, ext_SLSN={ext_slsn}", flush=True)
            time.sleep(0.4)
        
        # ALeRCE
        if ztf_id not in progress['alerce']:
            alerce_data = query_alerce(ztf_id)
            if alerce_data:
                progress['alerce'][ztf_id] = alerce_data
                progress['stats']['alerce_success'] += 1
                save_source_backup('alerce', progress['alerce'])  # Immediate backup
                n_probs = len([k for k in alerce_data.keys() if k.startswith('alerce_')])
                print(f"  ✅ ALeRCE: {n_probs} probabilities", flush=True)
            time.sleep(0.2)
        
        # Fink
        if ztf_id not in progress['fink']:
            fink_data = query_fink(ztf_id)
            if fink_data:
                progress['fink'][ztf_id] = fink_data
                progress['stats']['fink_success'] += 1
                save_source_backup('fink', progress['fink'])  # Immediate backup
                print(f"  ✅ Fink: class={fink_data.get('fink_class')}", flush=True)
            time.sleep(0.2)
        
        # Mark complete and save progress after EVERY object
        progress['completed'].append(ztf_id)
        save_progress(progress)
        
        # Print summary every 25 objects
        if (i % 25 == 0) or (i == len(remaining)):
            stats = progress['stats']
            print(f"\n  📊 Progress: {len(progress['completed'])}/{len(training_set)} objects", flush=True)
            print(f"     ANTARES: {stats['antares_success']} successes", flush=True)
            print(f"     Lasair:  {stats['lasair_success']} successes", flush=True)
            print(f"     ALeRCE:  {stats['alerce_success']} successes", flush=True)
            print(f"     Fink:    {stats['fink_success']} successes\n", flush=True)
    
    # Final save and summary
    save_progress(progress)
    
    print("=" * 80, flush=True)
    print("✅ DATA COLLECTION COMPLETE", flush=True)
    print("=" * 80, flush=True)
    print(f"\nCollected data for {len(progress['completed'])} objects:", flush=True)
    print(f"  ANTARES: {len(progress['antares'])} objects", flush=True)
    print(f"  Lasair:  {len(progress['lasair'])} objects", flush=True)
    print(f"  ALeRCE:  {len(progress['alerce'])} objects", flush=True)
    print(f"  Fink:    {len(progress['fink'])} objects", flush=True)
    print(f"\nMain progress: {PROGRESS_FILE}", flush=True)
    print(f"Individual backups:", flush=True)
    print(f"  {ANTARES_FILE}", flush=True)
    print(f"  {LASAIR_FILE}", flush=True)
    print(f"  {ALERCE_FILE}", flush=True)
    print(f"  {FINK_FILE}", flush=True)


if __name__ == '__main__':
    main()
