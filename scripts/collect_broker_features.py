#!/usr/bin/env python3
"""
Query full broker features for the 100 ALeRCE-sourced candidates.

Since these came FROM ALeRCE, they're guaranteed to have ALeRCE data.
We'll also try ANTARES, Lasair, and Fink for each.

This gives us a high-quality dataset with:
- 100 objects with full ALeRCE features
- 33 with TNS ground truth labels (8 SLSN-I + 3 TDE!)
- Partial coverage from other brokers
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
BROKER_DIR = DATA_DIR / 'processed' / 'broker_sourced'
BROKER_CANDIDATES = BROKER_DIR / 'broker_candidates.json'
OUTPUT_FILE = BROKER_DIR / 'broker_features.json'

# Load Lasair token
env_file = BASE_DIR / '.env'
LASAIR_TOKEN = None
if env_file.exists():
    with open(env_file) as f:
        for line in f:
            if '=' in line and 'LASAIR_TOKEN' in line:
                LASAIR_TOKEN = line.split('=', 1)[1].strip()
                break


def query_antares(ztf_id):
    """Query ANTARES for features."""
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
    
    try:
        req = urllib.request.Request(
            url,
            headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read())
            
            if data.get('count', 0) == 0:
                return None
            
            locus = data['results'][0]
            return {
                'antares_id': locus['locus_id'],
                'tags': locus.get('tags', []),
                'properties': locus.get('properties', {})
            }
    except:
        return None


def query_lasair(ztf_id, token):
    """Query Lasair for features."""
    if not token:
        return None
    
    try:
        url = f"https://lasair-ztf.lsst.ac.uk/api/objects/{ztf_id}/?token={token}"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read())
            return {
                'gmag': data.get('gmag'),
                'rmag': data.get('rmag'),
                'ext_tde': data.get('ext_tde', 0),
                'ext_SLSN': data.get('ext_SLSN', 0)
            }
    except:
        return None


def query_alerce(ztf_id):
    """Query ALeRCE for full features."""
    try:
        # Get probabilities
        url = f"https://api.alerce.online/ztf/v1/objects/{ztf_id}/probabilities"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        
        with urllib.request.urlopen(req, timeout=15) as response:
            prob_data = json.loads(response.read())
        
        # Get features
        url2 = f"https://api.alerce.online/ztf/v1/objects/{ztf_id}/features"
        req2 = urllib.request.Request(url2, headers={"Accept": "application/json"})
        
        with urllib.request.urlopen(req2, timeout=15) as response:
            feat_data = json.loads(response.read())
        
        # Get detections
        url3 = f"https://api.alerce.online/ztf/v1/objects/{ztf_id}/detections"
        req3 = urllib.request.Request(url3, headers={"Accept": "application/json"})
        
        with urllib.request.urlopen(req3, timeout=15) as response:
            det_data = json.loads(response.read())
        
        return {
            'probabilities': prob_data,
            'features': feat_data,
            'num_detections': len(det_data) if isinstance(det_data, list) else 0
        }
    except Exception as e:
        return None


def query_fink(ztf_id):
    """Query Fink for features."""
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
        
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read())
            
            if not data:
                return None
            
            latest = data[0] if isinstance(data, list) else data
            return {
                'fink_class': latest.get('v:classification'),
                'snn_sn_vs_all': latest.get('d:snn_sn_vs_all'),
                'snn_snia_vs_nonia': latest.get('d:snn_snia_vs_nonia')
            }
    except:
        return None


def main():
    """Query full features for all broker candidates."""
    print("=" * 80)
    print("COLLECTING FULL BROKER FEATURES")
    print("For 100 ALeRCE-sourced candidates")
    print("=" * 80)
    
    # Load candidates
    with open(BROKER_CANDIDATES) as f:
        candidates = json.load(f)
    
    print(f"\nLoaded {len(candidates)} broker candidates")
    
    # Filter to those with TNS labels (our training set)
    labeled = {k: v for k, v in candidates.items() if 'tns_label' in v}
    print(f"With TNS labels: {len(labeled)}")
    
    # Count positives
    positives = [k for k, v in labeled.items() if v['tns_label'] in ['SLSN-I', 'TDE']]
    print(f"Positives (SLSN-I + TDE): {len(positives)}")
    
    # Query all brokers for all labeled objects
    print(f"\n🔍 Querying all brokers for {len(labeled)} labeled objects...")
    
    features = {}
    
    for i, (ztf_id, candidate) in enumerate(labeled.items(), 1):
        print(f"\n[{i}/{len(labeled)}] {ztf_id} (TNS: {candidate['tns_label']})", flush=True)
        
        features[ztf_id] = {
            'ztf_id': ztf_id,
            'tns_label': candidate['tns_label'],
            'broker_source': candidate['source'],
            'timestamp': datetime.now().isoformat()
        }
        
        # ANTARES
        antares = query_antares(ztf_id)
        if antares:
            features[ztf_id]['antares'] = antares
            print(f"  ✅ ANTARES: {len(antares.get('properties', {}))} properties", flush=True)
        time.sleep(0.15)
        
        # Lasair
        lasair = query_lasair(ztf_id, LASAIR_TOKEN)
        if lasair:
            features[ztf_id]['lasair'] = lasair
            print(f"  ✅ Lasair: ext_tde={lasair.get('ext_tde')}, ext_SLSN={lasair.get('ext_SLSN')}", flush=True)
        time.sleep(0.4)
        
        # ALeRCE (guaranteed to exist since source is ALeRCE)
        alerce = query_alerce(ztf_id)
        if alerce:
            features[ztf_id]['alerce'] = alerce
            n_det = alerce.get('num_detections', 0)
            print(f"  ✅ ALeRCE: {n_det} detections", flush=True)
        time.sleep(0.2)
        
        # Fink
        fink = query_fink(ztf_id)
        if fink:
            features[ztf_id]['fink'] = fink
            print(f"  ✅ Fink: class={fink.get('fink_class')}", flush=True)
        time.sleep(0.2)
        
        # Save progress every 10 objects
        if i % 10 == 0:
            with open(OUTPUT_FILE, 'w') as f:
                json.dump(features, f, indent=2)
            print(f"  💾 Progress saved ({i}/{len(labeled)})", flush=True)
    
    # Final save
    with open(OUTPUT_FILE, 'w') as f:
        json.dump(features, f, indent=2)
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    n_antares = sum(1 for f in features.values() if 'antares' in f)
    n_lasair = sum(1 for f in features.values() if 'lasair' in f)
    n_alerce = sum(1 for f in features.values() if 'alerce' in f)
    n_fink = sum(1 for f in features.values() if 'fink' in f)
    
    print(f"Objects with features: {len(features)}")
    print(f"  ANTARES: {n_antares} ({100*n_antares/len(features):.1f}%)")
    print(f"  Lasair:  {n_lasair} ({100*n_lasair/len(features):.1f}%)")
    print(f"  ALeRCE:  {n_alerce} ({100*n_alerce/len(features):.1f}%)")
    print(f"  Fink:    {n_fink} ({100*n_fink/len(features):.1f}%)")
    
    print(f"\n✅ Saved to: {OUTPUT_FILE}")
    print(f"\nPositives: {len(positives)} (SLSN-I + TDE)")
    print(f"Negatives: {len(features) - len(positives)}")


if __name__ == '__main__':
    main()
