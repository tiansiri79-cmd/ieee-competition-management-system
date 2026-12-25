import hashlib
import hmac
import secrets


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(password,salt):
    return hashlib.pbkdf2_hmac('sha256',password.encode('utf8'),salt,600000)


def create(db,uid,login,role,password):
    login=login.strip()
    check(login and len(login)<=64 and not any(x.isspace() for x in login),'账号须为 1–64 个非空白字符')
    check(8<=len(password)<=128,'密码须为 8–128 位')
    salt=secrets.token_bytes(16)
    db.execute('INSERT INTO 账号 VALUES(%s,%s,%s,%s,%s)',(uid,login,salt,digest(password,salt),role))


def authenticate(db,login,password):
    row=db.execute('SELECT * FROM 账号 WHERE 登录名=%s',(str(login).strip(),)).fetchone()
    check(isinstance(password,str) and len(password)<=128,'账号或密码错误')
    encoded=digest(password,row['盐'] if row else bytes(16))
    check(row and hmac.compare_digest(encoded,row['摘要']),'账号或密码错误')
    return row['用户']


def change_password(db,uid,old,new):
    login=db.execute('SELECT 登录名 FROM 账号 WHERE 用户=%s',(uid,)).fetchone()[0]
    authenticate(db,login,old)
    check(isinstance(new,str) and 8<=len(new)<=128 and old!=new,'请使用与原密码不同的 8–128 位新密码')
    salt=secrets.token_bytes(16)
    db.execute('UPDATE 账号 SET 盐=%s,摘要=%s WHERE 用户=%s',(salt,digest(new,salt),uid))
