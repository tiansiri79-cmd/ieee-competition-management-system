# Windows 部署与验收 · MySQL 8.0

本指南适用于本机课程演示。验证环境为 Windows x64、MySQL Community Server 8.0.46、Python 3.12.16、PyMySQL 1.2.4。所有 PowerShell 命令从仓库根目录执行，标为 SQL 的命令在 mysql 客户端执行。双击启动脚本也需要 MySQL 已运行。

## 1　准备项目和数据库服务

新机器先安装 Git、Python 3.12 x64 和 MySQL 8.0.46 Windows x64 ZIP 版。使用 [MySQL 官方下载页](https://downloads.mysql.com/archives/community/) 获取压缩包。若已有相同版本的服务，跳过初始化，核对配置后进入第 2 步。

```powershell
git clone https://gitee.com/siri-tian/ieee-competition-management-system.git
Set-Location ieee-competition-management-system
$runtime = Join-Path (Resolve-Path ..).Path 'mysql80-runtime'
$bin = Join-Path $runtime 'mysql-8.0.46-winx64\bin'
```

**已有本机实例**　项目上级的 `mysql80-runtime` 中已有配置、数据目录和 `start-mysql.cmd`。先用 `Test-NetConnection 127.0.0.1 -Port 3306` 检查。若已运行，直接跳到第 4 步。若已初始化但未运行，在独立窗口执行 `..\mysql80-runtime\start-mysql.cmd` 并保持窗口打开。现有账号、库及 `.env` 无需重建。若使用 Windows 服务，改用管理员 PowerShell 执行 `Get-Service *mysql*` 和 `Start-Service MySQL80`，服务名按实际值替换。

**全新 ZIP 实例**　将压缩包解压至项目上级的 `mysql80-runtime`，确保 `$bin\mysqld.exe` 存在。以下示例只用于全新安装。不要覆盖已有配置或初始化已有数据目录。

```powershell
$ini = Join-Path $runtime 'my.ini'
$root = $runtime.Replace('\','/')
if ((Test-Path $ini) -or (Test-Path "$runtime\data")) { throw '检测到已有实例' }
@"
[mysqld]
basedir=$root/mysql-8.0.46-winx64
datadir=$root/data
bind-address=127.0.0.1
port=3306
mysqlx=OFF
default-storage-engine=InnoDB
character-set-server=utf8mb4
collation-server=utf8mb4_0900_bin
default-time-zone=+08:00
skip-log-bin
log_bin_trust_function_creators=1
sql-mode=STRICT_TRANS_TABLES,ONLY_FULL_GROUP_BY,NO_ZERO_DATE,NO_ZERO_IN_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION
"@ | Set-Content -LiteralPath $ini -Encoding ascii
& "$bin\mysqld.exe" "--defaults-file=$ini" --initialize --console
if ($LASTEXITCODE) { throw '初始化失败，请检查控制台日志' }
& "$bin\mysqld.exe" "--defaults-file=$ini" --console
```

示例配置路径用 ASCII 字符。妥善保管初始化输出的临时 root 口令。最后一行是日常启动命令，仅首次运行需要 `--initialize`。本例只监听回环地址，关闭二进制日志，仅适用于独立演示库。勿照搬到共享生产服务器。另开 PowerShell，重新设置上面的 `$runtime`、`$bin` 变量，执行以下命令。若以服务方式安装，将 `$bin` 设为对应的 MySQL bin 目录。

```powershell
& "$bin\mysql.exe" -h127.0.0.1 -P3306 -uroot -p --connect-expired-password --default-character-set=utf8mb4
```

首次用临时口令登录后，先执行 `ALTER USER 'root'@'localhost' IDENTIFIED BY '<新的随机管理口令>';`。下文所有尖括号口令都应替换为不同的强随机值。管理口令不交给应用，不放入命令行参数或版本库。

## 2　建库及分权

以管理员身份执行。以下 SQL 只用于新库。按默认的 MySQL 8.0 `partial_revokes=OFF` 授权，反斜线转义下划线，只有末尾的百分号作为通配符。

```sql
SELECT VERSION(), @@port, @@sql_mode, @@log_bin_trust_function_creators, @@partial_revokes;
CREATE DATABASE ieee_competition CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin;
CREATE USER 'ieee_app'@'127.0.0.1' IDENTIFIED BY '<应用随机口令>';
CREATE USER 'ieee_test'@'127.0.0.1' IDENTIFIED BY '<测试随机口令>';
GRANT SELECT, INSERT, UPDATE, DELETE, EXECUTE
  ON `ieee\_competition`.* TO 'ieee_app'@'127.0.0.1';
GRANT SELECT, INSERT, UPDATE, DELETE, EXECUTE, CREATE, DROP, REFERENCES,
  INDEX, ALTER, CREATE VIEW, SHOW VIEW, TRIGGER, CREATE ROUTINE, ALTER ROUTINE
  ON `ieee\_test\_%`.* TO 'ieee_test'@'127.0.0.1';
SHOW GRANTS FOR 'ieee_app'@'127.0.0.1';
SHOW GRANTS FOR 'ieee_test'@'127.0.0.1';
```

测试账号仅可管理 `ieee_test_` 前缀的隔离库。应用账号仅访问正式演示库，结构导入由管理员执行。禁止用 root 运行 Web 服务。

## 3　导入结构

在仓库根目录启动的 mysql 客户端执行下列命令。`SOURCE` 行单独执行，路径使用正斜线，命令末尾不加分号。

```sql
USE ieee_competition;
SOURCE sql/mysql80/schema_mysql80.sql
SELECT TABLE_TYPE,COUNT(*) FROM information_schema.tables
 WHERE TABLE_SCHEMA=DATABASE() GROUP BY TABLE_TYPE;
SELECT COUNT(*) FROM information_schema.triggers WHERE trigger_schema=DATABASE();
SELECT routine_type,routine_name FROM information_schema.routines WHERE routine_schema=DATABASE();
```

预期 28 张表、8 个视图、31 个触发器、1 个过程和 1 个函数。结构脚本不含数据或口令。也可按 01 至 05 顺序逐份导入，二选一。需要预载基础演示数据时，在空结构上执行 `SOURCE sql/mysql80/06_demo.sql`。首次启动自动补齐账号和按当天计算的九个项目，若跳过 06，应用会自行加载。勿在已有数据的库中重复导入。DDL 会隐式提交，中途失败时先诊断，在另一个空库验证修复。

## 4　Python 环境与本地配置

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

已有可用的 `.venv` 时跳过第一行。未安装 py 启动器时，将 `py -3.12` 换成 `& '实际路径\python.exe'`。本机也可用下面的命令定位随附的解释器。

```powershell
$rt = (Get-AppxPackage 'OpenAI.CodexPrimaryRuntime*' | Sort-Object Version -Descending | Select-Object -First 1).InstallLocation
& "$rt\dependencies\python\python.exe" --version
```

在本机编辑 `.env`，保留模板的 `MYSQL_HOST=127.0.0.1`、`MYSQL_PORT=3306` 和 `MYSQL_DATABASE=ieee_competition`。填写 `MYSQL_USER`、`MYSQL_PASSWORD`、`MYSQL_TEST_USER`、`MYSQL_TEST_PASSWORD`。每行一个键值对，不加引号。环境变量优先。应用登录口令和 MySQL 账号相互独立。不要发送或提交该文件。

## 5　验收与启动

```powershell
.\.venv\Scripts\python.exe -B verify_studio.py
.\.venv\Scripts\python.exe -B studio_v4/verify_flows.py
.\.venv\Scripts\python.exe -B studio.py --open
```

两个入口均应显示 `27/27 PASS`，各自创建并清理两个随机命名的测试库。测试会启动临时回环 HTTP 服务，无需先运行主应用。进入 [项目管理](http://127.0.0.1:8766/)，演示账号见 [README](../README.md)。Ctrl+C 停止 Web 服务。需要更换端口时添加 `--port 8798`。

## 6　模型与报告复核

以下命令从根目录运行。默认核对从合并 DDL 新建的隔离库。`--deployed` 还会只读比对已部署库，需要能查看表、视图、触发器与例程定义的元数据账号（`MYSQL_METADATA_USER` 和 `MYSQL_METADATA_PASSWORD`），或本机已配置的 `MYSQL_ROOT_PASSWORD`。请勿给应用账号增加管理权限。

```powershell
.\.venv\Scripts\python.exe -B docs/models/metadata.py
.\.venv\Scripts\python.exe -B docs/models/metadata.py --deployed
```

仅在有意同步 DDL 变更时加 `--write` 重建 JSON。脚本忽略库名限定符和例程的空白行。图形生成使用 Node.js、@viz-js/viz、Playwright 和 Chrome。使用第 4 步的 `$rt`，或在仓库外安装相同依赖并将 NODE_PATH 指向相应的 node_modules。

```powershell
$env:NODE_PATH = "$rt\dependencies\node\node_modules"
& "$rt\dependencies\node\bin\node.exe" docs/models/generate.cjs
& "$rt\dependencies\node\bin\node.exe" docs/report/render.cjs
```

三张总图提供 DOT、SVG 和单页矢量 PDF。DOT 固定坐标用 Graphviz `neato -n2` 渲染。浅色引用节点的编号指向同名父实体。修改模型后同步检查 HTML 中的示例结果、标题和解释，再重新导出报告。重建 22 页 Word、HTML 和 PDF 的完整顺序见 [README](../README.md)。分发离线 HTML 时保留 docs/models 和 docs/report/screenshots 目录，单独阅读可用 PDF。

## 7　备份、还原与排错

停止应用写入。以本机管理账号备份到忽略目录。`--result-file` 避免 Windows PowerShell 重定向改变 SQL 编码。

```powershell
New-Item -ItemType Directory -Path backups -Force | Out-Null
$dump = Join-Path $PWD ("backups\ieee-" + (Get-Date -Format yyyyMMdd-HHmmss) + ".sql")
& "$bin\mysqldump.exe" -h127.0.0.1 -uroot -p --single-transaction --no-tablespaces --routines --triggers --hex-blob --default-character-set=utf8mb4 "--result-file=$dump" ieee_competition
if ($LASTEXITCODE) { throw '备份失败，请检查错误' }
```

备份包含账号摘要和附件，需限制访问。还原时新建空库，在 mysql 客户端把下面的文件名换成实际备份名。不要先导入结构脚本。用原实例还原时保留原定义者账号，跨实例还原应先核对视图和例程的权限及库名引用。

```sql
CREATE DATABASE ieee_restore CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin;
USE ieee_restore;
SOURCE backups/ieee-YYYYMMDD-HHMMSS.sql
SELECT COUNT(*) FROM 报名;
SELECT COUNT(*) FROM 学分认定;
SHOW TRIGGERS;
SHOW PROCEDURE STATUS WHERE Db='ieee_restore';
```

检查行数、附件及视图结果后再为还原库配置独立应用授权并切换 `MYSQL_DATABASE`。确认前保留原库与原始备份。

| 症状 | 检查方法 |
|---|---|
| 连接被拒绝或 2003 | 检查服务、my.ini 和 3306 监听，同一数据目录只启动一个实例。 |
| 1045 / 1044 | 核对账号、口令、127.0.0.1 主机与 SHOW GRANTS，清理冲突环境变量。 |
| 1419 / 例程创建失败 | 核对本地信任设置、CREATE ROUTINE 和 TRIGGER 授权。 |
| 中文乱码或语法错误 | 客户端显式使用 utf8mb4 和 SOURCE，确认文件路径及 DELIMITER 被识别。 |
| 模块不存在 | 确认使用项目 .venv 解释器，重新按 requirements.txt 安装。 |
| 启动后端口占用 | 更换 --port，或直接访问已经运行的同一服务。 |
| 推送需要身份验证 | 使用 Windows 凭据管理器或 Gitee 认证界面。不要把口令写入远程 URL。 |
