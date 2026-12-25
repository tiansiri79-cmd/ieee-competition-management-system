"""Compare the canonical model with an isolated MySQL import and optionally the deployed schema."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import secrets
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from studio_v4.db import SQL, connect, config, Connection, Cursor

MODEL = HERE / 'schema_metadata.json'
QUERIES = {
    'tables': "table_name,engine,table_collation FROM tables WHERE table_schema=DATABASE() AND table_type='BASE TABLE' ORDER BY table_name",
    'columns': """c.table_name,c.ordinal_position,c.column_name,c.column_type,c.is_nullable,c.column_default,
        c.extra,c.generation_expression,c.collation_name FROM columns c JOIN information_schema.tables t
        USING(table_schema,table_name) WHERE c.table_schema=DATABASE() AND t.table_type='BASE TABLE'
        ORDER BY c.table_name,c.ordinal_position""",
    'foreign_keys': """k.table_name,k.constraint_name,k.referenced_table_name,
        GROUP_CONCAT(k.column_name ORDER BY k.ordinal_position) AS child_columns,
        GROUP_CONCAT(k.referenced_column_name ORDER BY k.ordinal_position) AS parent_columns,
        r.update_rule,r.delete_rule FROM key_column_usage k JOIN information_schema.referential_constraints r
        USING(constraint_schema,table_name,constraint_name)
        WHERE k.table_schema=DATABASE() GROUP BY 1,2,3,6,7 ORDER BY 1,2""",
    'indexes': """table_name,index_name,non_unique,index_type,is_visible,
        GROUP_CONCAT(column_name ORDER BY seq_in_index) AS fields,
        GROUP_CONCAT(CONCAT(collation,COALESCE(sub_part,'')) ORDER BY seq_in_index) AS ordering
        FROM statistics WHERE table_schema=DATABASE() GROUP BY 1,2,3,4,5 ORDER BY 1,2""",
    'checks': """constraint_name,check_clause FROM check_constraints WHERE constraint_schema=DATABASE() ORDER BY 1""",
    'views': 'table_name,view_definition,security_type,check_option FROM views WHERE table_schema=DATABASE() ORDER BY 1',
    'triggers': """trigger_name,event_manipulation,event_object_table,action_order,action_timing,action_statement
        FROM triggers WHERE trigger_schema=DATABASE() ORDER BY 1""",
    'routines': """routine_name,routine_type,dtd_identifier,routine_definition,sql_data_access,is_deterministic,security_type
        FROM routines WHERE routine_schema=DATABASE() ORDER BY 1""",
    'parameters': """specific_name,ordinal_position,parameter_mode,parameter_name,dtd_identifier
        FROM parameters WHERE specific_schema=DATABASE() ORDER BY 1,2"""
}


def extract(db):
    schema = db.execute('SELECT DATABASE()').fetchone()[0]
    result = {}
    for key, query in QUERIES.items():
        select, source = query.split(' FROM ', 1)
        rows = db.execute('SELECT '+select+' FROM information_schema.'+source)
        result[key] = [{k.lower(): value.replace(f'`{schema}`.', '').replace('\r\n','\n')
                        if isinstance(value, str) else value for k,value in dict(row).items()} for row in rows]
    # The CLI preserves blank lines where our Python importer skips comments.
    for routine in result['routines']:
        routine['routine_definition'] = '\n'.join(
            line for line in routine['routine_definition'].splitlines() if line.strip())
    # INFORMATION_SCHEMA mixes application indexes and InnoDB's supporting keys.
    ddl = (SQL/'02_indexes.sql').read_text('utf8')
    explicit = re.findall(r'CREATE (?:UNIQUE )?INDEX (\w+) ON|RENAME INDEX \w+ TO (\w+)', ddl)
    names = {a or b for a,b in explicit}
    result['explicit_indexes'] = [i['index_name'] for i in result['indexes'] if i['index_name'] in names]
    for key,n in dict(tables=28,columns=137,foreign_keys=39,checks=42,explicit_indexes=13,
                      views=8,triggers=31,routines=2).items():
        if len(result[key]) != n:
            raise ValueError(f'{schema}.{key}: {len(result[key])} != {n}')
    return result


def compare(expected, actual, label):
    errors = [key for key in expected.keys() | actual.keys() if expected.get(key)!=actual.get(key)]
    if errors:
        raise ValueError(f'{label}: mismatched sections {errors}')
    print(label, ', '.join(f'{k}={len(v)}' for k,v in actual.items()), '0 mismatches')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true',help='refresh from a clean DDL import')
    parser.add_argument('--deployed',action='store_true',help='also compare installed schema with a metadata reader')
    args = parser.parse_args()
    name = 'ieee_test_'+secrets.token_hex(8)
    with closing(connect(test_admin=True)) as admin:
        admin.execute(f'CREATE DATABASE {name} CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin')
        try:
            with closing(connect(name)) as db:
                db.run_script(SQL/'schema_mysql80.sql')
                snapshot = extract(db)
        finally:
            admin.execute(f'DROP DATABASE {name}')
    if args.write:
        MODEL.write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n','utf8')
    model = json.loads(MODEL.read_text('utf8'))
    compare(model, snapshot, 'clean import')
    if args.deployed:
        env = config()
        with closing(Connection(host=env['MYSQL_HOST'],port=int(env['MYSQL_PORT']),
                                user=env.get('MYSQL_METADATA_USER','root'),
                                password=env.get('MYSQL_METADATA_PASSWORD') or env['MYSQL_ROOT_PASSWORD'],
                                database=env['MYSQL_DATABASE'],charset='utf8mb4',cursorclass=Cursor)) as db:
            db.execute('START TRANSACTION READ ONLY')
            compare(model, extract(db), 'deployed')


if __name__ == '__main__':
    main()
