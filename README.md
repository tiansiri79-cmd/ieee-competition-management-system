# IEEE 荣誉班学科竞赛项目管理系统 · 选题 10

MySQL Community Server 8.0.46、Python 3.12、PyMySQL 与原生 JavaScript。系统支持竞赛办、学生、指导教师三类登录角色，通过项目管理、竞赛库和查询统计三个页面提供 27 个业务动作。

## GitHub Pages 交互演示

[打开在线演示](https://tiansiri79-cmd.github.io/ieee-competition-management-system/) · [GitHub 仓库](https://github.com/tiansiri79-cmd/ieee-competition-management-system) · [在线实验报告](https://tiansiri79-cmd.github.io/ieee-competition-management-system/report.html)

点击身份卡直接进入工作区。用 S1002 撤回并重提 #01，退出后选 T003 审核，再切换竞赛办查看结果。示例账号密码为 `Demo@2026`。本模式只在当前浏览器存储数据，不调用 Python 或 MySQL。演示账号、密码和附件均可被本机读取，请勿填写真实密码或上传个人资料。附件受浏览器存储配额限制。点击“重置演示数据”清除本浏览器的修改，恢复九个示例项目。

GitHub 仓库的 Settings → Pages → Source 选择 GitHub Actions。推送 master 后，工作流直接发布 site 目录，无需数据库密钥。若从分支根目录发布，index.html 会转到 site/index.html。只有工作流部署成功后在线地址才可用。

## Windows 快速开始

首次安装请按 [MySQL 部署与备份指南](docs/mysql80-deployment.md) 启动 MySQL、创建 ieee_competition 空库及独立的应用和测试账号。使用管理员在仓库根目录启动 mysql 客户端，依次执行以下命令。

```sql
USE ieee_competition;
SOURCE sql/mysql80/schema_mysql80.sql
```

结构只导入一次。首次启动时应用自动加载基础演示数据，建立账号和九个项目。后续启动保留已有数据。下面的 PowerShell 命令使用 Python 3.12；已有虚拟环境时跳过第一行。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

在 .env 填入本机应用和测试账号的口令。两个入口分别运行同一套 27 项验收，各自使用隔离测试库。成功输出 `27/27 PASS`。

```powershell
.\.venv\Scripts\python.exe -B verify_studio.py
.\.venv\Scripts\python.exe -B studio_v4/verify_flows.py
.\.venv\Scripts\python.exe -B studio.py --open
```

日常使用时，启动 MySQL 后双击 `启动协作版.cmd`，浏览器进入 [项目管理](http://127.0.0.1:8766/)。使用 Ctrl+C 停止应用。项目上级已有 ZIP 版实例时可通过 `..\mysql80-runtime\start-mysql.cmd` 启动数据库。

## 课程设计交付

- [深圳大学实验 4 报告（Word）](docs/深圳大学数据库系统实验4报告_2024401045_田希睿.docx) · [22 页 A4 PDF](docs/深圳大学数据库系统实验4报告_2024401045_田希睿.pdf) · [离线 HTML 报告](课程设计报告.html)（需保留 docs/report/screenshots 和 docs/models）
- [概念模型 CDM](docs/models/cdm_full.svg) · [逻辑模型 LDM](docs/models/ldm_full.svg) · [物理模型 PDM](docs/models/pdm_mysql80_full.svg) · [模型元数据及 DOT 源文件](docs/models/)
- [完整结构脚本](sql/mysql80/schema_mysql80.sql) · [分卷脚本](sql/mysql80/) · [模型复核与报告导出](docs/mysql80-deployment.md)
- 28 张表、39 组外键、42 个 CHECK、8 个视图、13 个显式索引、31 个触发器。存储过程 `sp_review_practice_credit` 负责审核与跨届替代，函数 `fn_student_effective_credits` 汇总当前有效学分。
- 历史 SQLite 文件 [schema.sql](studio_v4/schema.sql) 和 [studio_baseline_v5.sql](docs/studio_baseline_v5.sql) 仅供追溯。部署使用 sql/mysql80 下的文件。

## 演示登录

点击身份卡自动填充，再点击登录。下列演示账号的初始密码均为 `Demo@2026`。点击右上角姓名修改密码，修改后需手动输入新密码。切换账号请点退出。

| 角色 | 账号 | 演示场景 |
|---|---|---|
| 竞赛办 | admin · 林老师 | 为 #04 登记结果、审核 #05 学分、查看经费和差旅 |
| 学生 | S1002 · 陈晨 | #01 撤回与重提、#02 训练及作品提交 |
| 学生 | S1008 · 韩遥、S1009 · 徐然、S1006 · 梁悦 | #08 组队草稿、#05 分配申请、#07 已认定成果 |
| 指导教师 | T003 · 周宁 | 主导师审核 #01，独立评审匿名任务 |
| 指导教师 | T011 · 程知行 | 查看 #03 指导项目、#05 与 #07 成果 |
| 指导教师 | T012 · 陆明 | 第二位独立评委，登录后在待办评分 |

**系统完整演示**　[有声版](系统完整演示_有声版.mp4) · [无声版](系统完整演示_无声版.mp4)（均为 04:49，1080p，含章节标记和中文字幕）。另附[同步字幕](docs/系统完整演示字幕.srt)和[分镜与口播稿](docs/精简版5分钟演示分镜与口播稿.md)。实际操作演示会更新当前库。

## 页面和规则

- **项目管理**提供四列看板、角色待办及五个项目详情标签。队长按学号管理队员。报名提交后冻结名单，截止前可撤回。主导师审核通过后自动加入指导指派。
- **竞赛库**可按名称、主办单位、简介或参赛要求搜索，并组合筛选级别、推免类别和学科类别。点击「详情与指引」查看政策说明、资格、备赛步骤、官网和各届赛项。学生可从开放赛项申报，竞赛办可调整截止时间和赛项资格。
- **查询统计**提供七种按权限筛选的查询，支持排序、分页、搜索和导出当前筛选结果。项目综合查询与 CSV 包含竞赛级别和全部八项资料。学生的履历和学分仅显示本人记录。
- 分派专家前可提交新版本。先完成所有评委指派再开始评分。盲评只提供匿名任务及作品下载，上传前请自行清除文件内的姓名、学校和元数据。附件最大 5,000,000 字节。
- 最新作品、参赛报告、答辩材料齐备方可归档。获奖项目还需证书。学分由队长按团队标准分配、竞赛办一次审核。同一成果跨届须沿用标识，较高分值通过审核后才替换旧值。示例标准仅用于课程演示。

## 竞赛资料与推免口径

- 竞赛办的「新增竞赛」与「编辑竞赛」共用一个业务动作 `竞赛配置`。编辑时传入 `竞赛` 编号，保留原有届次、赛项和报名关联。`竞赛` 表新增学科类别、推免类别、推免说明、主办单位、参赛对象要求、竞赛简介、官网链接、参赛指引。项目「基本信息」也显示分类、资格与官网入口。
- 竞赛级别按国际级、国家级、省级、市级、校级初始化，五级均有示例认定规则。学科类别从七个方向中选择。推免类别参考深圳大学教务部[《深圳大学本科生学科竞赛管理办法（修订）》](https://jwb.szu.edu.cn/info/1358/2016.htm)中的三级分类，另设「未纳入推免」。具体赛项能否认定、成员排名和奖项要求以当年教务部清单及学院推免细则为准。实践学分仍按竞赛级别与奖等核定。
- 九项分类均为演示。I类为数学建模、电子设计，II类为智能汽车、计算机设计、中国高校计算机大赛、信息安全、工程创新，III类为广东省创新赛，深圳市模拟赛未纳入推免。校内组队人数和截止时间仅用于演示，正式报名请核对当届章程。
- 工程创新、广东省创新采用对应参考赛事资料。深圳市模拟赛参考[深圳“逐梦杯”](https://hrss.sz.gov.cn/ztfw/jycy/zx/content/post_2000232.html)，未设官网。电赛链接指向[电赛培训网信息发布栏](https://www.nuedc-training.com.cn/index/news)，大数据赛项指向[清华大学赛事页](https://nercbds.tsinghua.edu.cn/bdc.html)。智能汽车和工程实践使用 HTTP 公告页，请勿在非加密页面提交个人信息。
- 竞赛分类与官网链接由服务端和 MySQL 双重校验。链接可留空，仅允许 `https://` 或 `http://`，前端核验后以新标签页打开并设置 `noopener noreferrer`。

## 重建 Pages 与完整实验报告

使用未修改的 MySQL 演示库。构建脚本不导出真实凭据或账号摘要，遇到与已核验样例不符的数据会停止。Node.js 需要 Playwright 和本机 Chrome，随附运行环境的配置见部署指南第 6 节。以下命令从仓库根目录运行。静态测试和报告导出自动查找本地或 Codex 运行环境中的 Playwright，无需手动设置 NODE_PATH。collect_evidence.py 在临时库运行两套验证入口，复核已部署库结构并保存 SQL 查询结果。

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-docs.txt
.\.venv\Scripts\python.exe -B scripts/build_pages.py
node scripts/verify_pages.cjs
node docs/report/render.cjs --images
.\.venv\Scripts\python.exe -B docs/report/collect_evidence.py
.\.venv\Scripts\python.exe -B docs/report/build_word_report.py
.\.venv\Scripts\python.exe -B scripts/build_pages.py
node docs/report/render.cjs
node scripts/verify_pages.cjs --check
```

首次运行静态测试会保存浏览器截图，最后的 --check 只做回归。测试内置静态 HTTP 服务。手动预览可运行 `.\.venv\Scripts\python.exe -m http.server 8080 --bind 127.0.0.1 --directory site`，再访问 http://127.0.0.1:8080/。

## Git、GitHub 与 Gitee

主分支为 `master`。获取完整仓库后，在根目录按部署指南操作。Pages 提供独立的浏览器演示，真实数据库模式需要本机 Python 服务和 MySQL。

```powershell
git clone -o github https://github.com/tiansiri79-cmd/ieee-competition-management-system.git
Set-Location ieee-competition-management-system
git remote add origin https://gitee.com/siri-tian/ieee-competition-management-system.git
git log --oneline
```

提交前核对暂存内容。请勿提交 .env、数据库备份、真实师生材料和个人凭据。演示口令仅用于虚构数据。
