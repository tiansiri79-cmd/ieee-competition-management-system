"""Refresh the report from real MySQL test runs. Only disposable schemas receive writes."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier
import json
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from studio_v4.db import connect, DatabaseError
from studio_v4.verify_flows import fresh_schema, verify


def run(*args):
    out = subprocess.check_output([sys.executable, '-X', 'utf8', '-B', *args], cwd=ROOT, encoding='utf8')
    print(args[0], out.strip().splitlines()[-1], flush=True)
    return out


def collect():
    summary = {'tests': {}}
    for entry in ['verify_studio.py', 'studio_v4/verify_flows.py']:
        out = run(entry)
        rows = dict(re.findall(r'^(\d\d) PASS (.+)$', out, re.M))
        assert len(rows) == 27 and out.strip().endswith('27/27 PASS')
        summary['tests'][entry] = dict(sorted(rows.items()))
    summary['parity'] = run('docs/models/metadata.py', '--deployed').splitlines()
    assert len(summary['parity']) == 2 and all('0 mismatches' in s for s in summary['parity'])
    with fresh_schema() as schema, closing(connect(schema)) as db:
        summary['version'] = db.execute('SELECT VERSION()').fetchone()[0]
        summary['view'] = db.execute('SELECT 报名,成果标识,学生,标准,核定学分 FROM 学分认定 ORDER BY 学生').fetchall()
        summary['plans'] = []
        for sql in ["SELECT 编号 FROM 竞赛 WHERE 学科类别='数学建模' AND 推免类别='I类'",
                    'SELECT 截止时间 FROM 竞赛届次 WHERE 截止时间>=NOW()']:
            plan = db.execute('EXPLAIN '+sql).fetchone()
            summary['plans'].append([sql, {k: plan[k] for k in ('table','type','key','key_len','rows','Extra')}])
        try:
            with db:
                db.execute('INSERT INTO 专家任务(报名,教师,作品) SELECT 3,11,MAX(编号) FROM 作品 WHERE 报名=3')
        except DatabaseError as exc:
            assert exc.args[0] == 1644
            summary['trigger'] = exc.args
        else:
            raise AssertionError('Expected advisor recusal')
        def credits():
            return db.execute('SELECT fn_student_effective_credits(9),fn_student_effective_credits(6)').fetchone()
        db.begin()
        values = [credits()]
        db.execute("CALL sp_review_practice_credit(1,1,'通过','核实')").close()
        values.append(credits())
        db.rollback()
        values.append(credits())
        summary['function'] = values
        assert [float(x[0]) for x in values] == [2.5,4.5,2.5]
        # Reproduce the cross-edition application and transaction rollback of test 13.
        verify(db)
        summary['replacement'] = db.execute("""SELECT x.编号, r.学分,x.状态,x.审核人
            FROM 实践申请 x JOIN 认定规则 r ON x.规则=r.编号
            WHERE x.成果标识='sample01' ORDER BY x.编号""").fetchall()
        barrier = Barrier(2, timeout=10)
        def review(n):
            with closing(connect(schema)) as conn:
                barrier.wait()
                try:
                    with conn:
                        conn.execute("CALL sp_review_practice_credit(1,1,'通过','并发审核')").close()
                    return [n,'提交成功','已认定']
                except DatabaseError as err:
                    assert err.args[0] == 1644 and '已审核' in str(err)
                    return [n,*err.args]
        with ThreadPoolExecutor(max_workers=2) as pool:
            summary['concurrency'] = list(pool.map(review,['A','B']))
        assert sum(r[1]=='提交成功' for r in summary['concurrency']) == 1
    (HERE/'evidence.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,default=str)+'\n','utf8')


if __name__ == '__main__':
    collect()
