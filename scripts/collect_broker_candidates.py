#!/usr/bin/env python3
"""
Collect objects directly FROM brokers that they've flagged as SLSN/TDE candidates.

This is the REVERSE approach:
1. Query each broker for their SLSN/TDE candidate lists
2. Get full broker features for those objects (guaranteed to exist)
3. Cross-match with TNS/OTTER for ground truth labels
4. Merge with BTS-based collection for comprehensive dataset

Data flow:
  Broker SLSN/TDE lists → Full broker features → TNS cross-match → Training labels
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
OUTPUT_DIR = DATA_DIR / 'processed' / 'broker_sourced'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load Lasair token
env_file = BASE_DIR / '.env'
LASAIR_TOKEN = None
if env_file.exists():
    with open(env_file) as f:
        for line in f:
            if '=' in line and 'LASAIR_TOKEN' in line:
                LASAIR_TOKEN = line.split('=', 1)[1].strip()
                break


def get_lasair_slsn_candidates():
    """Get all objects in Lasair's ext_SLSN crossmatch (Sherlock)."""
    if not LASAIR_TOKEN:
        print("⚠️  No Lasair token")
        return []
    
    print("\n📡 Querying Lasair for SLSN candidates...")
    print("   Using Sherlock crossmatch: ext_SLSN > 0")
    
    candidates = []
    page = 1
    
    while True:
        try:
            # Lasair API - get objects with ext_SLSN > 0
            # Using object list endpoint with filters
            url = f"https://lasair-ztf.lsst.ac.uk/api/streams/2SH-SLSN/?token={LASAIR_TOKEN}&page={page}"
            
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read())
                
                if not data:
                    break
                
                candidates.extend(data)
                print(f"   Page {page}: {len(data)} objects", flush=True)
                
                if len(data) < 100:  # Last page
                    break
                
                page += 1
                time.sleep(1)
                
        except Exception as e:
            print(f"   ⚠️  Lasair stream query failed: {type(e).__name__}")
            break
    
    print(f"   ✅ Found {len(candidates)} SLSN candidates from Lasair")
    return candidates


def get_lasair_tde_candidates():
    """Get all objects in Lasair's ext_tde crossmatch."""
    if not LASAIR_TOKEN:
        return []
    
    print("\n📡 Querying Lasair for TDE candidates...")
    print("   Using Sherlock crossmatch: ext_tde > 0")
    
    candidates = []
    page = 1
    
    while True:
        try:
            url = f"https://lasair-ztf.lsst.ac.uk/api/streams/2SH-TDE/?token={LASAIR_TOKEN}&page={page}"
            
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read())
                
                if not data:
                    break
                
                candidates.extend(data)
                print(f"   Page {page}: {len(data)} objects", flush=True)
                
                if len(data) < 100:
                    break
                
                page += 1
                time.sleep(1)
                
        except Exception as e:
            print(f"   ⚠️  Lasair stream query failed: {type(e).__name__}")
            break
    
    print(f"   ✅ Found {len(candidates)} TDE candidates from Lasair")
    return candidates


def get_alerce_slsn_candidates():
    """Get SLSN candidates from ALeRCE classifier."""
    print("\n📡 Querying ALeRCE for SLSN candidates...")
    print("   Using stamp classifier: SLSN probability > 0.5")
    
    try:
        # ALeRCE API - query for high SLSN probability objects
        url = "https://api.alerce.online/ztf/v1/objects"
        params = urllib.parse.urlencode({
            'classifier': 'lc_classifier',
            'class': 'SLSN',
            'probability': 0.5,
            'page_size': 100
        })
        
        req = urllib.request.Request(f"{url}?{params}", headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read())
            
            items = data.get('items', [])
            print(f"   ✅ Found {len(items)} SLSN candidates from ALeRCE")
            return items
            
    except Exception as e:
        print(f"   ⚠️  ALeRCE query failed: {type(e).__name__}")
        return []


def get_fink_slsn_candidates():
    """Get SLSN candidates from Fink."""
    print("\n📡 Querying Fink for SLSN candidates...")
    print("   Using class: Early SN Ia candidate (Fink doesn't have explicit SLSN class)")
    
    try:
        # Fink API - get recent objects classified as SN
        url = "https://fink-portal.org/api/v1/latests"
        params = urllib.parse.urlencode({
            'class': 'Early SN Ia candidate',
            'n': 100
        })
        
        req = urllib.request.Request(f"{url}?{params}", headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read())
            
            print(f"   ✅ Found {len(data) if isinstance(data, list) else 0} candidates from Fink")
            return data if isinstance(data, list) else []
            
    except Exception as e:
        print(f"   ⚠️  Fink query failed: {type(e).__name__}")
        return []


def cross_match_with_tns(ztf_ids):
    """Cross-match ZTF IDs with TNS to get ground truth classifications."""
    print(f"\n🔍 Cross-matching {len(ztf_ids)} objects with TNS...")
    
    # Load our existing BTS data which has TNS cross-match
    bts_file = DATA_DIR / 'raw' / 'bts_labelled.json'
    tns_labels = {}
    
    if bts_file.exists():
        with open(bts_file) as f:
            bts_data = json.load(f)
            for obj in bts_data:
                tns_labels[obj['ztf_id']] = obj['type']
        
        print(f"   Loaded {len(tns_labels)} TNS labels from BTS catalog")
    
    # Match
    matched = {}
    for ztf_id in ztf_ids:
        if ztf_id in tns_labels:
            matched[ztf_id] = tns_labels[ztf_id]
    
    print(f"   ✅ Matched {len(matched)}/{len(ztf_ids)} objects with TNS labels")
    print(f"   Label breakdown:")
    from collections import Counter
    label_counts = Counter(matched.values())
    for label, count in label_counts.most_common():
        print(f"     {label}: {count}")
    
    return matched


def main():
    """Main collection loop - get broker candidates."""
    print("=" * 80)
    print("BROKER-SOURCED DATA COLLECTION")
    print("Querying brokers directly for their SLSN/TDE candidate lists")
    print("=" * 80)
    
    all_candidates = {}
    
    # 1. Get Lasair SLSN candidates
    lasair_slsn = get_lasair_slsn_candidates()
    for obj in lasair_slsn:
        ztf_id = obj if isinstance(obj, str) else obj.get('objectId')
        if ztf_id:
            all_candidates[ztf_id] = {
                'source': 'lasair_slsn',
                'data': obj,
                'timestamp': datetime.utcnow().isoformat()
            }
    
    # 2. Get Lasair TDE candidates
    lasair_tde = get_lasair_tde_candidates()
    for obj in lasair_tde:
        ztf_id = obj if isinstance(obj, str) else obj.get('objectId')
        if ztf_id:
            if ztf_id not in all_candidates:
                all_candidates[ztf_id] = {
                    'source': 'lasair_tde',
                    'data': obj,
                    'timestamp': datetime.utcnow().isoformat()
                }
            else:
                all_candidates[ztf_id]['source'] += ',lasair_tde'
    
    # 3. Get ALeRCE SLSN candidates
    alerce_slsn = get_alerce_slsn_candidates()
    for obj in alerce_slsn:
        ztf_id = obj if isinstance(obj, str) else obj.get('oid')
        if ztf_id:
            if ztf_id not in all_candidates:
                all_candidates[ztf_id] = {
                    'source': 'alerce_slsn',
                    'data': obj,
                    'timestamp': datetime.utcnow().isoformat()
                }
            else:
                all_candidates[ztf_id]['source'] += ',alerce_slsn'
    
    # 4. Get Fink candidates
    fink_candidates = get_fink_slsn_candidates()
    for obj in fink_candidates:
        ztf_id = obj if isinstance(obj, str) else obj.get('i:objectId')
        if ztf_id:
            if ztf_id not in all_candidates:
                all_candidates[ztf_id] = {
                    'source': 'fink',
                    'data': obj,
                    'timestamp': datetime.utcnow().isoformat()
                }
            else:
                all_candidates[ztf_id]['source'] += ',fink'
    
    print(f"\n📊 Total unique candidates from all brokers: {len(all_candidates)}")
    
    # 5. Cross-match with TNS for ground truth labels
    ztf_ids = list(all_candidates.keys())
    tns_labels = cross_match_with_tns(ztf_ids)
    
    # Add TNS labels to candidates
    for ztf_id, label in tns_labels.items():
        if ztf_id in all_candidates:
            all_candidates[ztf_id]['tns_label'] = label
    
    # 6. Save results
    output_file = OUTPUT_DIR / 'broker_candidates.json'
    with open(output_file, 'w') as f:
        json.dump(all_candidates, f, indent=2)
    
    print(f"\n✅ Saved {len(all_candidates)} broker candidates to:")
    print(f"   {output_file}")
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total broker candidates: {len(all_candidates)}")
    print(f"With TNS labels: {len(tns_labels)} ({100*len(tns_labels)/len(all_candidates):.1f}%)")
    print(f"\nLabel distribution (TNS cross-match):")
    from collections import Counter
    label_counts = Counter(tns_labels.values())
    for label, count in sorted(label_counts.items(), key=lambda x: -x[1])[:10]:
        print(f"  {label:20s}: {count:4d}")
    
    print(f"\nBroker source distribution:")
    source_counts = Counter(c['source'] for c in all_candidates.values())
    for source, count in source_counts.most_common():
        print(f"  {source:30s}: {count:4d}")
    
    print("\nNext steps:")
    print("  1. Merge broker_candidates.json with BTS-based collection")
    print("  2. Query full broker features for all candidates")
    print("  3. Build training matrix")


if __name__ == '__main__':
    main()
