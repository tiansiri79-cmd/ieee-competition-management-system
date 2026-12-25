"""MySQL 8.0 connections. Each request owns a connection and transaction."""
import base64
from datetime import date, datetime
from decimal import Decimal
import os
from pathlib import Path
import re

import pymysql

ROOT = Path(__file__).resolve().parent
SQL = ROOT.parent / 'sql' / 'mysql80'
DatabaseError = pymysql.MySQLError


def config():
    env = ROOT.parent / '.env'
    values = {}
    if env.exists():
        for line in env.read_text(encoding='utf-8-sig').splitlines():
            if line.strip() and not line.lstrip().startswith('#'):
                key, value = line.split('=', 1)
                values[key.strip()] = value.strip()
    return {**values, **os.environ}


def database_message(error):
    code = error.args[0]
    if code == 1644:
        return error.args[1]
    if code == 1062:
        return '已有相同记录，请检查后提交'
    if code in (1451, 1452):
        return '关联记录不存在或仍在使用'
    if code in (3819, 1048, 1264, 1292, 1366, 1406):
        return '请检查各字段的内容和数值范围'
    if code in (1205, 1213):
        return '数据正在更新，请刷新后重试'
    return '数据库操作失败，请检查连接或联系管理员'


def json_value(value):
    if isinstance(value, datetime):
        return value.isoformat(' ')
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, bytes):
        return base64.b64encode(value).decode('ascii')
    raise TypeError(type(value).__name__)


class Row(tuple):
    """Ordered SQL results supporting both tuple unpacking and named access."""
    def __new__(cls, names, values):
        row = super().__new__(cls, (json_value(v) if isinstance(v, date) else v for v in values))
        row.names = names
        return row

    def keys(self):
        return self.names

    def __getitem__(self, key):
        return super().__getitem__(self.names.index(key) if isinstance(key, str) else key)


class Cursor(pymysql.cursors.Cursor):
    def fetchone(self):
        values = super().fetchone()
        if values is not None:
            return Row(tuple(field[0] for field in self.description), values)

    def fetchall(self):
        names = tuple(field[0] for field in self.description)
        return [Row(names, values) for values in super().fetchall()]

    def __iter__(self):
        return iter(self.fetchall())


class Connection(pymysql.connections.Connection):
    def execute(self, sql, params=None):
        cursor = self.cursor()
        cursor.execute(sql, params or None)
        return cursor

    def executemany(self, sql, params):
        with self.cursor() as cursor:
            return cursor.executemany(sql, params)

    def __enter__(self):
        self.begin()
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            self.commit()
        else:
            self.rollback()

    def run_script(self, path):
        """Read our line-delimited SQL exports, including routine bodies."""
        delimiter, lines = ';', []
        for line in path.read_text(encoding='utf8').splitlines():
            if line.startswith('DELIMITER '):
                delimiter = line.split()[1]
            elif line.strip() and not line.lstrip().startswith('--'):
                lines.append(line)
                if line.rstrip().endswith(delimiter):
                    self.execute('\n'.join(lines).rstrip()[:-len(delimiter)]).close()
                    lines.clear()
        if lines:
            raise ValueError(f'Unterminated SQL in {path}')


def connect(test_schema=None, *, test_admin=False):
    settings = config()
    testing = test_schema is not None or test_admin
    if test_schema is not None and not re.fullmatch(r'ieee_test_[a-f0-9]{16}', test_schema):
        raise ValueError('无效的测试数据库名')
    prefix = 'MYSQL_TEST_' if testing else 'MYSQL_'
    db = Connection(
        host=settings.get('MYSQL_HOST', '127.0.0.1'),
        port=int(settings.get('MYSQL_PORT', 3306)),
        user=settings[prefix + 'USER'], password=settings[prefix + 'PASSWORD'],
        database=test_schema if testing else settings['MYSQL_DATABASE'],
        charset='utf8mb4', binary_prefix=True, cursorclass=Cursor,
        autocommit=True, connect_timeout=5,
    )
    db.execute("SET SESSION time_zone='+08:00', transaction_isolation='READ-COMMITTED', group_concat_max_len=1048576")
    return db
