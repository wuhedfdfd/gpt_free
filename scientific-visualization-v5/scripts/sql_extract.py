"""Read-only, streaming SQLite extraction with schema, query and hash evidence."""
import argparse
import csv
import hashlib
import json
import sqlite3
from pathlib import Path

def extract(database, query_file, output, parameters=None):
    database, query_file, output = map(Path, (database, query_file, output))
    if not database.is_file():
        raise ValueError('Database missing')
    if output.exists() and any(output.iterdir()):
        raise ValueError('Use a fresh output directory')
    output.mkdir(parents=True, exist_ok=True)
    query = query_file.read_text(encoding='utf-8')
    params = parameters or {}
    connection = sqlite3.connect(database.resolve().as_uri()+'?mode=ro', uri=True)
    connection.execute('PRAGMA query_only=ON')
    schema = []
    for name, typ, sql in connection.execute("SELECT name,type,sql FROM sqlite_master WHERE type IN ('table','view') ORDER BY name"):
        quoted = '"'+name.replace('"','""')+'"'
        schema.append({'name':name,'type':typ,'sql':sql,'columns':[list(r) for r in connection.execute('PRAGMA table_info('+quoted+')')]})
    try:
        cursor=connection.execute(query,params)
        if cursor.description is None:
            raise ValueError('Query must return a table')
        headers=[x[0] for x in cursor.description]
        if len(headers)!=len(set(headers)):
            raise ValueError('Query has duplicate output names; use explicit aliases')
        count=0; nulls={h:0 for h in headers}
        with (output/'query.csv').open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f);w.writerow(headers)
            for row in cursor:
                if any(isinstance(v,bytes) for v in row):
                    raise ValueError('BLOB output requires explicit conversion')
                w.writerow(row)
                count+=1
                for h,v in zip(headers,row):
                    nulls[h]+=v is None
        report={'status':'completed','database':database.name,'database_sha256':hashlib.sha256(database.read_bytes()).hexdigest(),
                'query':query,'parameters':params,'rows':count,'null_counts':nulls,'schema':schema,
                'warning':'CSV represents SQL NULL as empty; null_counts retained. This does not validate query semantics or join cardinality.'}
        (output/'query.sql').write_text(query,encoding='utf-8')
        (output/'query_evidence.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
        return report
    finally:
        connection.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('database');p.add_argument('query_file');p.add_argument('output_dir')
    p.add_argument('--parameters',help='JSON file of bound parameters')
    a=p.parse_args()
    extract(a.database,a.query_file,a.output_dir,json.loads(Path(a.parameters).read_text()) if a.parameters else None)
