"""Inventory final artifacts. Does not establish scientific validity."""
import argparse
import hashlib
import json
from pathlib import Path

def audit(root):
    root = Path(root)
    records = []
    for p in sorted(root.rglob('*')):
        if not p.is_file() or p.name == 'integrity.json':
            continue
        raw = p.read_bytes()
        item = dict(path=p.relative_to(root).as_posix(), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        if p.suffix == '.json':
            try:
                json.loads(raw.decode('utf-8'), parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))
                item['json_valid'] = True
            except (ValueError, UnicodeError) as exc:
                item.update(json_valid=False, error=str(exc))
        records.append(item)
    return {'scope': 'File integrity only; no scientific correctness claim', 'files': records}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output_dir')
    args = parser.parse_args()
    root = Path(args.output_dir)
    if not root.is_dir():
        parser.error('output_dir must be an existing directory')
    result = audit(root)
    (root / 'integrity.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    print(json.dumps({'files': len(result['files']), 'invalid_json': sum(x.get('json_valid') is False for x in result['files'])}))
    raise SystemExit(any(x.get('json_valid') is False for x in result['files']))
