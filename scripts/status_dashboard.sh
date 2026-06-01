#!/bin/bash
# Data Collection Status Dashboard

clear
echo "================================================================================"
echo "           DUAL DATA COLLECTION STATUS - Real-time Dashboard"
echo "================================================================================"
echo ""

# Collection 1: BTS-based (711 objects from human-curated catalog)
echo "📚 Collection 1: BTS-BASED (Human-Curated Spectroscopic Labels)"
echo "────────────────────────────────────────────────────────────────────────────────"
cd /Users/hasnain.cheena/masters
python3 -c "
import json
try:
    with open('data/processed/collection_progress.json') as f:
        p = json.load(f)
    completed = len(p.get('completed', []))
    stats = p.get('stats', {})
    print(f'  Progress: {completed}/711 objects ({100*completed/711:.1f}%)')
    print(f'  ANTARES: {stats.get(\"antares_success\", 0)} successes')
    print(f'  Lasair:  {stats.get(\"lasair_success\", 0)} successes')
    print(f'  ALeRCE:  {stats.get(\"alerce_success\", 0)} successes')
    print(f'  Fink:    {stats.get(\"fink_success\", 0)} successes')
except:
    print('  Status: Starting up...')
"
echo ""

# Collection 2: Broker-sourced (33 labeled objects from ALeRCE)
echo "🤖 Collection 2: BROKER-SOURCED (ALeRCE SLSN Candidates + TNS Labels)"
echo "────────────────────────────────────────────────────────────────────────────────"
python3 -c "
import json
try:
    with open('data/processed/broker_sourced/broker_features.json') as f:
        features = json.load(f)
    n_objects = len(features)
    n_antares = sum(1 for f in features.values() if 'antares' in f)
    n_lasair = sum(1 for f in features.values() if 'lasair' in f)
    n_alerce = sum(1 for f in features.values() if 'alerce' in f)
    n_fink = sum(1 for f in features.values() if 'fink' in f)
    
    positives = sum(1 for f in features.values() if f.get('tns_label') in ['SLSN-I', 'TDE'])
    
    print(f'  Progress: {n_objects}/33 labeled objects ({100*n_objects/33:.1f}%)')
    print(f'  Positives: {positives} (SLSN-I + TDE)')
    print(f'  ANTARES: {n_antares} objects ({100*n_antares/n_objects:.1f}%)' if n_objects > 0 else '  ANTARES: 0 objects')
    print(f'  Lasair:  {n_lasair} objects ({100*n_lasair/n_objects:.1f}%)' if n_objects > 0 else '  Lasair:  0 objects')
    print(f'  ALeRCE:  {n_alerce} objects ({100*n_alerce/n_objects:.1f}%)' if n_objects > 0 else '  ALeRCE:  0 objects')
    print(f'  Fink:    {n_fink} objects ({100*n_fink/n_objects:.1f}%)' if n_objects > 0 else '  Fink:    0 objects')
except FileNotFoundError:
    print('  Status: Starting up...')
except json.JSONDecodeError:
    print('  Status: Writing data...')
except Exception as e:
    print(f'  Status: {type(e).__name__}')
"
echo ""

echo "📊 COMBINED DATASET PROJECTION"
echo "────────────────────────────────────────────────────────────────────────────────"
echo "  Once complete:"
echo "    • BTS-based:     0-50 objects with broker features (sparse but diverse)"
echo "    • Broker-sourced: 33 objects with guaranteed ALeRCE features"
echo "    • Total positives: 11+ SLSN-I/TDE with full broker data"
echo "    • Total dataset:  50-100 objects for training"
echo ""

echo "🔧 MONITORING COMMANDS"
echo "────────────────────────────────────────────────────────────────────────────────"
echo "  Watch Collection 1: tail -f data/collection.log"
echo "  Watch Collection 2: tail -f data/broker_features.log"
echo "  Re-run dashboard:   bash scripts/status_dashboard.sh"
echo ""

echo "⏱️  Updated: $(date '+%Y-%m-%d %H:%M:%S')"
echo "================================================================================"
