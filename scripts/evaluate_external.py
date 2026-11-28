"""Per-record benchmark rule diagnostic without inventing sub-hour PaySim timing."""
import argparse
import json
from pathlib import Path
from backend.app.services.adapters import PaySimAdapter, CICIDSAdapter
from backend.app.detection.rule_engine import RuleEngine
from backend.app.evaluation.metrics import binary

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', choices=['paysim','cicids'])
    parser.add_argument('input', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    adapter = PaySimAdapter() if args.source == 'paysim' else CICIDSAdapter()
    actual, predicted = [], []
    engine = RuleEngine()
    for event in adapter.read(args.input):
        actual.append(event.ground_truth)
        predicted.append(engine.detect([event])['predicted_label'])
    result = {'source':args.source, 'evaluation_unit':'record', 'metrics':binary(actual,predicted), 'adapter_statistics':dict(adapter.stats), 'limitations':['Per-record rule diagnostic, not a trained benchmark model.', 'PaySim hour-level timestamps do not establish ten-minute transfer velocity.', 'CIC rate rule is illustrative; no attack-category performance claim is implied.']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
