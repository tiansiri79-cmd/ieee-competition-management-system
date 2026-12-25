PRAGMA foreign_keys=OFF;
BEGIN TRANSACTION;
CREATE TABLE 专家任务(
 编号 INTEGER PRIMARY KEY,报名 INTEGER NOT NULL REFERENCES 报名,教师 INTEGER NOT NULL REFERENCES 教师,作品 INTEGER NOT NULL,
 UNIQUE(报名,教师),UNIQUE(编号,报名,作品),FOREIGN KEY(报名,作品) REFERENCES 作品(报名,编号));
INSERT INTO "专家任务" VALUES(1,3,3,2);
INSERT INTO "专家任务" VALUES(2,3,12,2);
INSERT INTO "专家任务" VALUES(3,4,11,3);
INSERT INTO "专家任务" VALUES(4,4,12,3);
INSERT INTO "专家任务" VALUES(5,5,3,4);
INSERT INTO "专家任务" VALUES(6,5,12,4);
INSERT INTO "专家任务" VALUES(7,7,3,5);
INSERT INTO "专家任务" VALUES(8,7,12,5);
CREATE TABLE 作品 (
  编号 INTEGER PRIMARY KEY,报名 INTEGER NOT NULL REFERENCES 报名,名称 TEXT NOT NULL CHECK(length(trim(名称))>0),说明 TEXT NOT NULL CHECK(length(trim(说明))>0)
);
INSERT INTO "作品" VALUES(1,3,'原型初稿','首次验证');
INSERT INTO "作品" VALUES(2,3,'手语实时翻译助手','含测试集、实验结果及复现说明');
INSERT INTO "作品" VALUES(3,4,'低功耗环境感知节点','含测试集、实验结果及复现说明');
INSERT INTO "作品" VALUES(4,5,'校园无障碍导航','含测试集、实验结果及复现说明');
INSERT INTO "作品" VALUES(5,7,'城市用电负荷预测','含测试集、实验结果及复现说明');
CREATE TABLE 备赛计划 (
  编号 INTEGER PRIMARY KEY,报名 INTEGER NOT NULL REFERENCES 报名,到期日 TEXT CHECK(到期日 IS NULL OR date(到期日) IS 到期日),状态 TEXT NOT NULL DEFAULT '进行中' CHECK(状态 IN ('进行中','已完成')),目标 TEXT NOT NULL CHECK(length(trim(目标))>0)
);
INSERT INTO "备赛计划" VALUES(1,2,'2026-12-31','进行中','完成原型测试与答辩彩排');
INSERT INTO "备赛计划" VALUES(2,3,'2026-12-19','已完成','完成原型测试与答辩彩排');
INSERT INTO "备赛计划" VALUES(3,4,'2026-12-12','已完成','完成原型测试与答辩彩排');
INSERT INTO "备赛计划" VALUES(4,5,'2026-11-30','已完成','完成原型测试与答辩彩排');
INSERT INTO "备赛计划" VALUES(5,7,'2026-10-20','已完成','完成原型测试与答辩彩排');
INSERT INTO "备赛计划" VALUES(6,9,'2026-12-29','进行中','完成原型测试与答辩彩排');
CREATE TABLE 奖项 (
  编号 INTEGER PRIMARY KEY,报名 INTEGER NOT NULL REFERENCES 报名 UNIQUE,奖等 TEXT NOT NULL CHECK(length(trim(奖等))>0)
);
INSERT INTO "奖项" VALUES(1,5,'一等奖');
INSERT INTO "奖项" VALUES(2,7,'二等奖');
CREATE TABLE 学生 (
  编号 INTEGER PRIMARY KEY REFERENCES 用户,学号 TEXT NOT NULL UNIQUE,班级 TEXT NOT NULL CHECK(length(trim(班级))>0)
);
INSERT INTO "学生" VALUES(2,'S1002','IEEE 荣誉班');
INSERT INTO "学生" VALUES(4,'S1004','IEEE 荣誉班');
INSERT INTO "学生" VALUES(5,'S1005','IEEE 荣誉班');
INSERT INTO "学生" VALUES(6,'S1006','IEEE 荣誉班');
INSERT INTO "学生" VALUES(7,'S1007','IEEE 荣誉班');
INSERT INTO "学生" VALUES(8,'S1008','IEEE 荣誉班');
INSERT INTO "学生" VALUES(9,'S1009','IEEE 荣誉班');
INSERT INTO "学生" VALUES(10,'S1010','IEEE 荣誉班');
CREATE TABLE 实践分配(申请 INTEGER NOT NULL REFERENCES 实践申请,学生 INTEGER NOT NULL REFERENCES 学生,
 百分值 INTEGER NOT NULL CHECK(typeof(百分值)='integer' AND 百分值>=0),PRIMARY KEY(申请,学生));
INSERT INTO "实践分配" VALUES(1,9,200);
INSERT INTO "实践分配" VALUES(1,10,100);
INSERT INTO "实践分配" VALUES(2,6,350);
INSERT INTO "实践分配" VALUES(2,9,250);
CREATE TABLE 实践申请(
 编号 INTEGER PRIMARY KEY,奖项 INTEGER NOT NULL REFERENCES 奖项,申请人 INTEGER NOT NULL REFERENCES 学生,
 规则 INTEGER NOT NULL REFERENCES 认定规则,成果标识 TEXT NOT NULL CHECK(length(成果标识) BETWEEN 2 AND 80),
 状态 TEXT NOT NULL DEFAULT '待审核' CHECK(状态 IN ('待审核','已退回','已认定','已替代')),
 审核人 INTEGER REFERENCES 用户,意见 TEXT,提交时间 TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
INSERT INTO "实践申请" VALUES(1,1,9,5,'ieee-005','待审核',NULL,NULL,'2026-12-22 03:30:00');
INSERT INTO "实践申请" VALUES(2,2,6,2,'ieee-007','已认定',1,'证书与团队分配一致。','2026-11-20 03:30:00');
CREATE TABLE 差旅 (
  编号 INTEGER PRIMARY KEY,报名 INTEGER NOT NULL,经费 INTEGER NOT NULL,出发地 TEXT NOT NULL CHECK(length(trim(出发地))>0),目的地 TEXT NOT NULL CHECK(length(trim(目的地))>0),事由 TEXT NOT NULL CHECK(length(trim(事由))>0),FOREIGN KEY(报名,经费) REFERENCES 经费(报名,编号)
);
INSERT INTO "差旅" VALUES(1,5,4,'深圳','广州','决赛答辩');
INSERT INTO "差旅" VALUES(2,7,5,'深圳','珠海','决赛答辩');
CREATE TABLE 成员 (
  队伍 INTEGER NOT NULL REFERENCES 队伍,学生 INTEGER NOT NULL REFERENCES 学生,角色 TEXT NOT NULL CHECK(角色 IN ('队长','队员')),PRIMARY KEY(队伍,学生)
);
INSERT INTO "成员" VALUES(1,2,'队长');
INSERT INTO "成员" VALUES(1,4,'队员');
INSERT INTO "成员" VALUES(2,2,'队长');
INSERT INTO "成员" VALUES(2,4,'队员');
INSERT INTO "成员" VALUES(3,5,'队长');
INSERT INTO "成员" VALUES(3,6,'队员');
INSERT INTO "成员" VALUES(4,7,'队长');
INSERT INTO "成员" VALUES(4,8,'队员');
INSERT INTO "成员" VALUES(5,9,'队长');
INSERT INTO "成员" VALUES(5,10,'队员');
INSERT INTO "成员" VALUES(6,4,'队长');
INSERT INTO "成员" VALUES(6,6,'队员');
INSERT INTO "成员" VALUES(7,6,'队长');
INSERT INTO "成员" VALUES(7,9,'队员');
INSERT INTO "成员" VALUES(8,8,'队长');
INSERT INTO "成员" VALUES(8,5,'队员');
INSERT INTO "成员" VALUES(9,2,'队长');
INSERT INTO "成员" VALUES(9,7,'队员');
CREATE TABLE 报名 (
  编号 INTEGER PRIMARY KEY,队伍 INTEGER NOT NULL REFERENCES 队伍,赛项 INTEGER NOT NULL REFERENCES 赛项,状态 TEXT NOT NULL DEFAULT '草稿', 项目名称 TEXT NOT NULL CHECK(length(trim(项目名称))>0), 简介 TEXT NOT NULL CHECK(length(trim(简介))>0), 主导师 INTEGER NOT NULL REFERENCES 教师,UNIQUE(队伍)
);
INSERT INTO "报名" VALUES(1,1,1,'待审核','智能感知终端','围绕智能感知终端开展数据采集、方案验证和原型测试。',3);
INSERT INTO "报名" VALUES(2,2,2,'备赛中','城市慢行交通流量预测','围绕城市慢行交通流量预测开展数据采集、方案验证和原型测试。',3);
INSERT INTO "报名" VALUES(3,3,3,'已提交','手语实时翻译助手','围绕手语实时翻译助手开展数据采集、方案验证和原型测试。',11);
INSERT INTO "报名" VALUES(4,4,4,'已评审','低功耗环境感知节点','围绕低功耗环境感知节点开展数据采集、方案验证和原型测试。',3);
INSERT INTO "报名" VALUES(5,5,5,'已获奖','校园无障碍导航','围绕校园无障碍导航开展数据采集、方案验证和原型测试。',11);
INSERT INTO "报名" VALUES(6,6,6,'已退回','复杂路况下的智能巡线','围绕复杂路况下的智能巡线开展数据采集、方案验证和原型测试。',3);
INSERT INTO "报名" VALUES(7,7,7,'已归档','城市用电负荷预测','围绕城市用电负荷预测开展数据采集、方案验证和原型测试。',11);
INSERT INTO "报名" VALUES(8,8,8,'草稿','轻量化遥感图像分割','围绕轻量化遥感图像分割开展数据采集、方案验证和原型测试。',3);
INSERT INTO "报名" VALUES(9,9,9,'备赛中','隐私保护数据可视化','围绕隐私保护数据可视化开展数据采集、方案验证和原型测试。',11);
CREATE TABLE 指导指派 (
  报名 INTEGER NOT NULL REFERENCES 报名,教师 INTEGER NOT NULL REFERENCES 教师,PRIMARY KEY(报名,教师)
);
INSERT INTO "指导指派" VALUES(2,3);
INSERT INTO "指导指派" VALUES(3,11);
INSERT INTO "指导指派" VALUES(4,3);
INSERT INTO "指导指派" VALUES(5,11);
INSERT INTO "指导指派" VALUES(7,11);
INSERT INTO "指导指派" VALUES(9,11);
CREATE TABLE 提交材料 (
  编号 INTEGER PRIMARY KEY,作品 INTEGER NOT NULL REFERENCES 作品,分类 TEXT NOT NULL CHECK(分类 IN ('作品','参赛报告','答辩材料')),来源说明 TEXT NOT NULL,
  文件名 TEXT NOT NULL CHECK(length(trim(文件名))>0),文件 BLOB NOT NULL,提交时间 TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(作品,分类)
);
INSERT INTO "提交材料" VALUES(1,1,'作品','原创','初稿.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E5889DE7A8BF','2026-12-19 07:42:00');
INSERT INTO "提交材料" VALUES(2,2,'作品','原创','匿名作品与实验结果.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E58CBFE5908DE4BD9CE59381E4B88EE5AE9EE9AA8CE7BB93E69E9C','2026-12-20 07:42:00');
INSERT INTO "提交材料" VALUES(3,2,'参赛报告','原创','参赛报告.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E58F82E8B59BE68AA5E5918A','2026-12-21 07:42:00');
INSERT INTO "提交材料" VALUES(4,2,'答辩材料','原创','答辩材料.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E7AD94E8BEA9E69D90E69699','2026-12-22 07:42:00');
INSERT INTO "提交材料" VALUES(5,3,'作品','原创','匿名作品与实验结果.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E58CBFE5908DE4BD9CE59381E4B88EE5AE9EE9AA8CE7BB93E69E9C','2026-12-12 07:42:00');
INSERT INTO "提交材料" VALUES(6,3,'参赛报告','原创','参赛报告.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E58F82E8B59BE68AA5E5918A','2026-12-13 07:42:00');
INSERT INTO "提交材料" VALUES(7,3,'答辩材料','原创','答辩材料.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E7AD94E8BEA9E69D90E69699','2026-12-14 07:42:00');
INSERT INTO "提交材料" VALUES(8,4,'作品','原创','匿名作品与实验结果.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E58CBFE5908DE4BD9CE59381E4B88EE5AE9EE9AA8CE7BB93E69E9C','2026-11-30 07:42:00');
INSERT INTO "提交材料" VALUES(9,4,'参赛报告','原创','参赛报告.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E58F82E8B59BE68AA5E5918A','2026-12-01 07:42:00');
INSERT INTO "提交材料" VALUES(10,4,'答辩材料','原创','答辩材料.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E7AD94E8BEA9E69D90E69699','2026-12-02 07:42:00');
INSERT INTO "提交材料" VALUES(11,5,'作品','原创','匿名作品与实验结果.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E58CBFE5908DE4BD9CE59381E4B88EE5AE9EE9AA8CE7BB93E69E9C','2026-10-20 07:42:00');
INSERT INTO "提交材料" VALUES(12,5,'参赛报告','原创','参赛报告.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E58F82E8B59BE68AA5E5918A','2026-10-21 07:42:00');
INSERT INTO "提交材料" VALUES(13,5,'答辩材料','原创','答辩材料.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E7AD94E8BEA9E69D90E69699','2026-10-22 07:42:00');
CREATE TABLE 教师 (
  编号 INTEGER PRIMARY KEY REFERENCES 用户,工号 TEXT NOT NULL UNIQUE,院系 TEXT NOT NULL CHECK(length(trim(院系))>0)
);
INSERT INTO "教师" VALUES(3,'T003','信息工程学院');
INSERT INTO "教师" VALUES(11,'T011','人工智能学院');
INSERT INTO "教师" VALUES(12,'T012','计算机学院');
CREATE TABLE 状态历史 (
  编号 INTEGER PRIMARY KEY,报名 INTEGER NOT NULL REFERENCES 报名,状态 TEXT NOT NULL CHECK(length(trim(状态))>0),变更时间 TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO "状态历史" VALUES(1,1,'草稿','2026-12-16 08:12:00');
INSERT INTO "状态历史" VALUES(2,1,'待审核','2026-12-23 11:35:00');
INSERT INTO "状态历史" VALUES(3,2,'草稿','2026-11-30 08:12:00');
INSERT INTO "状态历史" VALUES(4,2,'待审核','2026-12-11 11:35:00');
INSERT INTO "状态历史" VALUES(5,2,'备赛中','2026-12-15 02:08:00');
INSERT INTO "状态历史" VALUES(6,3,'草稿','2026-11-19 08:12:00');
INSERT INTO "状态历史" VALUES(7,3,'待审核','2026-11-26 11:35:00');
INSERT INTO "状态历史" VALUES(8,3,'备赛中','2026-12-01 02:08:00');
INSERT INTO "状态历史" VALUES(9,3,'已提交','2026-12-19 07:42:00');
INSERT INTO "状态历史" VALUES(10,4,'草稿','2026-11-04 08:12:00');
INSERT INTO "状态历史" VALUES(11,4,'待审核','2026-11-15 11:35:00');
INSERT INTO "状态历史" VALUES(12,4,'备赛中','2026-11-18 02:08:00');
INSERT INTO "状态历史" VALUES(13,4,'已提交','2026-12-12 07:42:00');
INSERT INTO "状态历史" VALUES(14,4,'已评审','2026-12-21 06:25:00');
INSERT INTO "状态历史" VALUES(15,5,'草稿','2026-10-05 08:12:00');
INSERT INTO "状态历史" VALUES(16,5,'待审核','2026-10-16 11:35:00');
INSERT INTO "状态历史" VALUES(17,5,'备赛中','2026-10-21 02:08:00');
INSERT INTO "状态历史" VALUES(18,5,'已提交','2026-11-30 07:42:00');
INSERT INTO "状态历史" VALUES(19,5,'已评审','2026-12-08 06:25:00');
INSERT INTO "状态历史" VALUES(20,5,'已获奖','2026-12-16 01:30:00');
INSERT INTO "状态历史" VALUES(21,6,'草稿','2026-12-12 08:12:00');
INSERT INTO "状态历史" VALUES(22,6,'待审核','2026-12-19 11:35:00');
INSERT INTO "状态历史" VALUES(23,6,'已退回','2026-12-22 03:20:00');
INSERT INTO "状态历史" VALUES(24,7,'草稿','2026-08-20 08:12:00');
INSERT INTO "状态历史" VALUES(25,7,'待审核','2026-09-01 11:35:00');
INSERT INTO "状态历史" VALUES(26,7,'备赛中','2026-09-05 02:08:00');
INSERT INTO "状态历史" VALUES(27,7,'已提交','2026-10-20 07:42:00');
INSERT INTO "状态历史" VALUES(28,7,'已评审','2026-10-31 06:25:00');
INSERT INTO "状态历史" VALUES(29,7,'已获奖','2026-11-12 01:30:00');
INSERT INTO "状态历史" VALUES(30,7,'已归档','2026-11-28 09:05:00');
INSERT INTO "状态历史" VALUES(31,8,'草稿','2026-12-21 08:12:00');
INSERT INTO "状态历史" VALUES(32,9,'草稿','2026-11-25 08:12:00');
INSERT INTO "状态历史" VALUES(33,9,'待审核','2026-12-06 11:35:00');
INSERT INTO "状态历史" VALUES(34,9,'备赛中','2026-12-10 02:08:00');
CREATE TABLE 用户 (
  编号 INTEGER PRIMARY KEY,姓名 TEXT NOT NULL CHECK(length(trim(姓名))>0),身份 TEXT NOT NULL CHECK(身份 IN ('竞赛办','学生','指导教师'))
);
INSERT INTO "用户" VALUES(1,'林老师','竞赛办');
INSERT INTO "用户" VALUES(2,'陈晨','学生');
INSERT INTO "用户" VALUES(3,'周宁','指导教师');
INSERT INTO "用户" VALUES(4,'许舟','学生');
INSERT INTO "用户" VALUES(5,'苏澄','学生');
INSERT INTO "用户" VALUES(6,'梁悦','学生');
INSERT INTO "用户" VALUES(7,'王凯','学生');
INSERT INTO "用户" VALUES(8,'韩遥','学生');
INSERT INTO "用户" VALUES(9,'徐然','学生');
INSERT INTO "用户" VALUES(10,'高远','学生');
INSERT INTO "用户" VALUES(11,'程知行','指导教师');
INSERT INTO "用户" VALUES(12,'陆明','指导教师');
CREATE TABLE 申报历史 (
 编号 INTEGER PRIMARY KEY, 报名 INTEGER NOT NULL REFERENCES 报名,
 操作者 INTEGER NOT NULL REFERENCES 用户, 动作 TEXT NOT NULL CHECK(动作 IN ('提交','退回','通过','撤回')),
 意见 TEXT, 办理时间 TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK(动作<>'退回' OR (意见 IS NOT NULL AND length(trim(意见))>0))
);
INSERT INTO "申报历史" VALUES(1,1,2,'提交',NULL,'2026-12-23 11:35:00');
INSERT INTO "申报历史" VALUES(2,2,2,'提交',NULL,'2026-12-11 11:35:00');
INSERT INTO "申报历史" VALUES(3,2,3,'通过','分工清晰，同意参赛。','2026-12-15 02:08:00');
INSERT INTO "申报历史" VALUES(4,3,5,'提交',NULL,'2026-11-26 11:35:00');
INSERT INTO "申报历史" VALUES(5,3,11,'通过','分工清晰，同意参赛。','2026-12-01 02:08:00');
INSERT INTO "申报历史" VALUES(6,4,7,'提交',NULL,'2026-11-15 11:35:00');
INSERT INTO "申报历史" VALUES(7,4,3,'通过','分工清晰，同意参赛。','2026-11-18 02:08:00');
INSERT INTO "申报历史" VALUES(8,5,9,'提交',NULL,'2026-10-16 11:35:00');
INSERT INTO "申报历史" VALUES(9,5,11,'通过','分工清晰，同意参赛。','2026-10-21 02:08:00');
INSERT INTO "申报历史" VALUES(10,6,4,'提交',NULL,'2026-12-19 11:35:00');
INSERT INTO "申报历史" VALUES(11,6,3,'退回','请补充不同光照条件下的对照实验。','2026-12-22 03:20:00');
INSERT INTO "申报历史" VALUES(12,7,6,'提交',NULL,'2026-09-01 11:35:00');
INSERT INTO "申报历史" VALUES(13,7,11,'通过','分工清晰，同意参赛。','2026-09-05 02:08:00');
INSERT INTO "申报历史" VALUES(14,9,2,'提交',NULL,'2026-12-06 11:35:00');
INSERT INTO "申报历史" VALUES(15,9,11,'通过','分工清晰，同意参赛。','2026-12-10 02:08:00');
CREATE TABLE 竞赛 (
  编号 INTEGER PRIMARY KEY,名称 TEXT NOT NULL UNIQUE,级别 INTEGER NOT NULL REFERENCES 竞赛级别,
  学科类别 TEXT NOT NULL CHECK(学科类别 IN ('人工智能与大数据','电子与嵌入式','软件与程序设计','数学建模','网络与信息安全','智能机器人与控制','创新创业与工程综合')),
  推免类别 TEXT NOT NULL CHECK(推免类别 IN ('I类','II类','III类','未纳入推免')),
  推免说明 TEXT NOT NULL DEFAULT '',
  主办单位 TEXT NOT NULL DEFAULT '',
  参赛对象要求 TEXT NOT NULL DEFAULT '',
  竞赛简介 TEXT NOT NULL DEFAULT '',
  官网链接 TEXT NOT NULL DEFAULT '' CHECK(官网链接 = '' OR 官网链接 GLOB 'https://*' OR 官网链接 GLOB 'http://*'),
  参赛指引 TEXT NOT NULL DEFAULT ''
);
INSERT INTO "竞赛" VALUES(1,'大学生工程创新挑战赛',2,'创新创业与工程综合','II类','请核对工程实践类赛事的正式名称及入选赛道。分类仅供演示，以当年教务部清单和学院推免细则为准。','中国大学生工程实践与创新能力大赛组委会（参考赛事）','适合大二及以上本科生，鼓励机械、电子与计算机专业跨院组队，能完成原型加工和联调。','以中国大学生工程实践与创新能力大赛为原型。校选展示智能感知终端，晋级后按任务书进行现场调试和性能测试。','http://www.gcxl.edu.cn/new/index.html','向校工程训练中心提交方案和分工表。预留六周制作样机，逐项记录精度、功耗和成本，赛前备齐图纸、演示视频与备件。');
INSERT INTO "竞赛" VALUES(2,'全国大学生数学建模竞赛',2,'数学建模','I类','请区分全国奖与赛区奖，保存论文及获奖证书。分类仅供演示，以当年教务部清单和学院推免细则为准。','中国工业与应用数学学会','本科组面向在校本科生，专业不限，每队至多三人。建议搭配建模、编程与论文写作能力。','在限定时间内从真实问题中选题，建立模型、计算求解并检验结论。论文经赛区评阅后择优推荐至全国评阅。','https://www.mcm.edu.cn/','通过学校竞赛负责人报名。提前四周用历年赛题限时合练，赛前确认论文模板、匿名要求与提交账号。按时提交论文及支撑材料并核对回执。');
INSERT INTO "竞赛" VALUES(3,'中国大学生计算机设计大赛',2,'软件与程序设计','II类','按作品所属大类及最终获奖阶段核对认定范围。分类仅供演示，以当年教务部清单和学院推免细则为准。','中国大学生计算机设计大赛组织委员会','面向在籍本科生，适合程序设计、交互设计等专业跨学科合作。须能说明本人贡献和素材来源。','以原创数字作品参赛，经过校赛、省赛推荐进入国赛。人工智能应用类重点展示场景、实现与用户体验。','https://jsjds.blcu.edu.cn/','按校赛通知选定作品类别，提前一个月完成可运行版本。提交作品、说明书和演示视频，附第三方素材授权，答辩前在新设备上试运行。');
INSERT INTO "竞赛" VALUES(4,'全国大学生电子设计竞赛',2,'电子与嵌入式','I类','全国竞赛与专题赛分开核对，认定时提交对应组别的证书。分类仅供演示，以当年教务部清单和学院推免细则为准。','全国大学生电子设计竞赛组委会','本科组适合掌握电路、单片机与仪器测量的在校生。校内可跨专业招募，正式参赛按三人组队。','根据统一发布的题目限时设计、装配和调试电子系统，提交实物及设计报告，接受功能测试与综合测评。','https://www.nuedc-training.com.cn/index/news','从电赛培训网的信息发布栏查看通知，经学校电赛负责人报名。提前六周分工练习模拟电路、嵌入式开发与测量，按公布清单备料。封装前复测关键指标并整理报告。');
INSERT INTO "竞赛" VALUES(5,'广东省大学生创新大赛',3,'创新创业与工程综合','III类','请核对广东省分赛的赛道、奖项及团队成员排序。分类仅供演示，以当年教务部清单和学院推免细则为准。','广东省教育厅等（中国国际大学生创新大赛广东省分赛）','校内面向在校本科生招募，鼓励技术、设计和经管专业联合组队。正式报名须核实赛道对学籍及创业时间的要求。','以中国国际大学生创新大赛广东省分赛为参考。团队从校园或社会需求出发，经过校内遴选、省赛评审和项目路演。','https://cy.ncss.cn/','按校赛通知在全国大学生创业服务网登记。提前一个月完成用户访谈与原型验证，上传计划书、路演稿及权属证明，校推后核对省赛材料版本。');
INSERT INTO "竞赛" VALUES(6,'全国大学生智能汽车竞赛',2,'智能机器人与控制','II类','分赛区成绩和全国总决赛成绩须分别核验。分类仅供演示，以当年教务部清单和学院推免细则为准。','中国自动化学会','适合自动化、电子、计算机等专业在校生跨专业组队，建议具备传感器调试、控制算法或机械装配经验。','围绕指定组别制作自主行驶模型车。通过分区赛选拔后参加总决赛，按赛道任务完成情况和行驶表现评定成绩。','http://www.smartcarrace.com/','联系校队确认组别及车模限制。提前两个月搭建测试赛道，分阶段验证循迹、速度控制和抗干扰能力，按通知提交技术报告并携车检录。');
INSERT INTO "竞赛" VALUES(7,'中国高校计算机大赛',2,'人工智能与大数据','II类','请按大数据挑战赛的独立赛项名称核验获奖记录。分类仅供演示，以当年教务部清单和学院推免细则为准。','清华大学、大数据系统软件国家工程研究中心（大数据挑战赛）','校内面向各年级学生，专业不限。建议具备 Python、统计学习和数据清洗经验，跨校组队资格以赛项章程为准。','大数据挑战赛以实际数据开展预测建模。团队在线提交结果，晋级后提交可复现的方案并答辩。','https://nercbds.tsinghua.edu.cn/bdc.html','从大赛官网进入大数据挑战赛平台，注册并绑定队员。首周跑通基线，按时间划分验证集。封榜前检查提交格式，保留代码、依赖版本与训练日志。');
INSERT INTO "竞赛" VALUES(8,'深圳市大学生科技创新大赛',4,'人工智能与大数据','未纳入推免','本市级示例未纳入推免。市级获奖能否认定为学院实践成果，须另向所在学院确认。分类仅供演示，以当年教务部清单和学院推免细则为准。','深圳市人力资源和社会保障局等（参考深圳“逐梦杯”）','校内招募在深高校本科生，鼓励人工智能、地理信息等专业交叉组队，须能说明数据授权和模型评估方法。','市级教学模拟赛，以城市治理中的算法应用为题，依次进行方案初审、原型展示和现场答辩。','','向学院竞赛联系人登记，预留三周准备脱敏样本与对照实验。提交项目摘要、指标表和演示视频，校内推荐后凭通知参加路演。');
INSERT INTO "竞赛" VALUES(9,'全国大学生信息安全竞赛',2,'网络与信息安全','II类','请核实作品赛与其他赛项的认定口径，保留作品署名页。分类仅供演示，以当年教务部清单和学院推免细则为准。','教育部高等学校网络空间安全专业教学指导委员会（作品赛）','适合网络安全、软件工程等专业本科生，鼓励跨专业协作。应掌握安全设计、隐私保护与软件测试基础。','作品赛围绕信息安全实际需求提交原创系统或方案，经过材料初评后，入围团队现场演示并答辩。','https://www.ciscn.cn/','在竞赛官网选择作品赛并完成校内备案。提前五周明确应用场景，使用授权样本测试，提交设计文档、演示视频和运行说明，决赛前离线彩排。');
CREATE TABLE 竞赛届次 (
  竞赛 INTEGER NOT NULL REFERENCES 竞赛,
  届次 TEXT NOT NULL CHECK(length(trim(届次))>0),
  截止时间 TEXT NOT NULL CHECK(datetime(截止时间) IS 截止时间),
  PRIMARY KEY(竞赛,届次)
);
INSERT INTO "竞赛届次" VALUES(1,'2026','2026-12-30 18:00:00');
INSERT INTO "竞赛届次" VALUES(2,'2026','2026-12-17 18:00:00');
INSERT INTO "竞赛届次" VALUES(3,'2026','2026-12-04 18:00:00');
INSERT INTO "竞赛届次" VALUES(4,'2026','2026-11-20 18:00:00');
INSERT INTO "竞赛届次" VALUES(5,'2026','2026-10-24 18:00:00');
INSERT INTO "竞赛届次" VALUES(6,'2026','2026-12-28 18:00:00');
INSERT INTO "竞赛届次" VALUES(7,'2026','2026-09-08 18:00:00');
INSERT INTO "竞赛届次" VALUES(8,'2026','2026-12-29 18:00:00');
INSERT INTO "竞赛届次" VALUES(9,'2026','2026-12-12 18:00:00');
CREATE TABLE 竞赛级别 (
  编号 INTEGER PRIMARY KEY,名称 TEXT NOT NULL UNIQUE
);
INSERT INTO "竞赛级别" VALUES(1,'国际级');
INSERT INTO "竞赛级别" VALUES(2,'国家级');
INSERT INTO "竞赛级别" VALUES(3,'省级');
INSERT INTO "竞赛级别" VALUES(4,'市级');
INSERT INTO "竞赛级别" VALUES(5,'校级');
CREATE TABLE 经费 (
  编号 INTEGER PRIMARY KEY,报名 INTEGER NOT NULL REFERENCES 报名,用途 TEXT NOT NULL CHECK(length(trim(用途))>0),金额分 INTEGER NOT NULL CHECK(typeof(金额分)='integer' AND 金额分>0),UNIQUE(报名,编号)
);
INSERT INTO "经费" VALUES(1,2,'原型材料',11000);
INSERT INTO "经费" VALUES(2,3,'原型材料',12200);
INSERT INTO "经费" VALUES(3,4,'原型材料',13400);
INSERT INTO "经费" VALUES(4,5,'赛场交通',14600);
INSERT INTO "经费" VALUES(5,7,'赛场交通',17000);
INSERT INTO "经费" VALUES(6,9,'原型材料',19400);
CREATE TABLE 经验 (
  编号 INTEGER PRIMARY KEY,报名 INTEGER NOT NULL REFERENCES 报名,作者 INTEGER NOT NULL REFERENCES 学生,心得 TEXT NOT NULL CHECK(length(trim(心得))>0)
);
INSERT INTO "经验" VALUES(1,5,10,'提前做无障碍路线实测，记录坡道宽度和电梯位置。');
INSERT INTO "经验" VALUES(2,7,9,'按时间切分训练集，避免未来用电量进入历史预测。');
CREATE TABLE 认定规则 (
  编号 INTEGER PRIMARY KEY,级别 INTEGER NOT NULL REFERENCES 竞赛级别,奖等 TEXT NOT NULL CHECK(length(trim(奖等))>0),学分 INTEGER NOT NULL CHECK(typeof(学分)='integer' AND 学分>0),UNIQUE(级别,奖等)
);
INSERT INTO "认定规则" VALUES(1,2,'一等奖',8);
INSERT INTO "认定规则" VALUES(2,2,'二等奖',6);
INSERT INTO "认定规则" VALUES(3,2,'三等奖',5);
INSERT INTO "认定规则" VALUES(4,3,'特等奖',5);
INSERT INTO "认定规则" VALUES(5,3,'一等奖',3);
INSERT INTO "认定规则" VALUES(6,3,'二等奖',2);
INSERT INTO "认定规则" VALUES(7,3,'三等奖',1);
INSERT INTO "认定规则" VALUES(8,1,'一等奖',10);
INSERT INTO "认定规则" VALUES(9,1,'二等奖',8);
INSERT INTO "认定规则" VALUES(10,1,'三等奖',6);
INSERT INTO "认定规则" VALUES(11,4,'一等奖',2);
INSERT INTO "认定规则" VALUES(12,4,'二等奖',1);
INSERT INTO "认定规则" VALUES(13,5,'一等奖',1);
CREATE TABLE 训练记录 (
  编号 INTEGER PRIMARY KEY,记录人 INTEGER NOT NULL REFERENCES 学生,计划 INTEGER NOT NULL REFERENCES 备赛计划,内容 TEXT NOT NULL CHECK(length(trim(内容))>0),记录时间 TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO "训练记录" VALUES(1,4,1,'本科组完成首轮对照实验，整理了 30 组测试数据。','2026-12-22 10:20:00');
INSERT INTO "训练记录" VALUES(2,6,2,'人工智能应用完成首轮对照实验，整理了 30 组测试数据。','2026-12-09 10:20:00');
INSERT INTO "训练记录" VALUES(3,8,3,'智能硬件完成首轮对照实验，整理了 30 组测试数据。','2026-11-28 10:20:00');
INSERT INTO "训练记录" VALUES(4,10,4,'智慧校园完成首轮对照实验，整理了 30 组测试数据。','2026-11-07 10:20:00');
INSERT INTO "训练记录" VALUES(5,9,5,'大数据挑战赛完成首轮对照实验，整理了 30 组测试数据。','2026-09-27 10:20:00');
INSERT INTO "训练记录" VALUES(6,7,6,'作品赛完成首轮对照实验，整理了 30 组测试数据。','2026-12-20 10:20:00');
CREATE TABLE 证书 (
  编号 INTEGER PRIMARY KEY,奖项 INTEGER NOT NULL REFERENCES 奖项,证书号 TEXT NOT NULL UNIQUE,文件名 TEXT NOT NULL CHECK(length(trim(文件名))>0),文件 BLOB NOT NULL
);
INSERT INTO "证书" VALUES(1,1,'IEEE-2026-005','获奖证书.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E88EB7E5A596E8AF81E4B9A6');
INSERT INTO "证书" VALUES(2,2,'IEEE-2026-007','获奖证书.txt',X'E8AFBEE5A082E6A0B7E4BE8B20C2B720E88EB7E5A596E8AF81E4B9A6');
CREATE TABLE 评审(
 编号 INTEGER PRIMARY KEY,任务 INTEGER NOT NULL UNIQUE,报名 INTEGER NOT NULL,作品 INTEGER NOT NULL,
 创新 INTEGER NOT NULL CHECK(创新 BETWEEN 0 AND 100),技术 INTEGER NOT NULL CHECK(技术 BETWEEN 0 AND 100),
 展示 INTEGER NOT NULL CHECK(展示 BETWEEN 0 AND 100),意见 TEXT NOT NULL CHECK(length(trim(意见))>0),
 得分 INTEGER GENERATED ALWAYS AS (CAST((创新*4+技术*4+展示*2+5)/10 AS INTEGER)) STORED,
 FOREIGN KEY(任务,报名,作品) REFERENCES 专家任务(编号,报名,作品),
 FOREIGN KEY(报名,作品) REFERENCES 作品(报名,编号));
INSERT INTO "评审" VALUES(1,3,4,3,94,93,88,'验证完整，建议扩大样本范围。');
INSERT INTO "评审" VALUES(2,4,4,3,94,94,88,'验证完整，建议扩大样本范围。');
INSERT INTO "评审" VALUES(3,5,5,4,95,85,88,'验证完整，建议扩大样本范围。');
INSERT INTO "评审" VALUES(4,6,5,4,95,94,88,'验证完整，建议扩大样本范围。');
INSERT INTO "评审" VALUES(5,7,7,5,97,85,88,'验证完整，建议扩大样本范围。');
INSERT INTO "评审" VALUES(6,8,7,5,97,94,88,'验证完整，建议扩大样本范围。');
CREATE TABLE 账号(
 用户 INTEGER PRIMARY KEY REFERENCES 用户, 登录名 TEXT NOT NULL UNIQUE COLLATE NOCASE,
 盐 BLOB NOT NULL, 摘要 BLOB NOT NULL, 岗位 TEXT NOT NULL CHECK(岗位 IN ('竞赛办','学生','指导教师')));
INSERT INTO "账号" VALUES(1,'admin',X'A41928A10BD1AAB17A13AC08B11BF235',X'2E2644EF0AD75C8E387F8D80A2594A3CB00D67A2303FEB7D1D4074A0C302700C','竞赛办');
INSERT INTO "账号" VALUES(2,'S1002',X'ACA9893D1BDF9CDDBAD1171AAB17A4D8',X'CC555DB8CD96018FA1DE2CB9696A72C503FCFA8A3CE6AB697EE6405F50B43421','学生');
INSERT INTO "账号" VALUES(3,'T003',X'0F6E59CF78E583D094797AAE929C13D3',X'F67223BC3BED4AB2115D9E0A6A9C2B250A57EF25CE7356F74249B90651F26B78','指导教师');
INSERT INTO "账号" VALUES(4,'S1004',X'B2F55270C9501F8ED2BF9A8C6858351B',X'322630B9AD5CF6A88F936DD1ACDA7DB6B6E5D8CD2A305BC91FD14099E79CA217','学生');
INSERT INTO "账号" VALUES(5,'S1005',X'5044BB5617BD648808F788183E0E5CCE',X'D8F367AB401794DEC5865749BEEF47E9F84FFA425E910E564F8F8A63215C830A','学生');
INSERT INTO "账号" VALUES(6,'S1006',X'574AB39BC38F1A585F544FF85EFA5730',X'856B0D5D92670441BEA8597E9E8EC80295E8E4EC832DEEED86FFB7BE54FF88B7','学生');
INSERT INTO "账号" VALUES(7,'S1007',X'3AD112609F86DB015F1254303D773C86',X'F9936E9F3E43679118E0B31C2C2DE26AE4F089E1C3F03294DCBB02E3E8EB87B8','学生');
INSERT INTO "账号" VALUES(8,'S1008',X'8C62FD7220346136F10C92F85BF3FC51',X'19034F4331C7962CA727C71BB39E5C9F67F82BFD986DF031C37BE307E0ABFF83','学生');
INSERT INTO "账号" VALUES(9,'S1009',X'27FE85C20F0733FC7FD6B4D6FEB9BC2D',X'9542303879EB825173C140D41E82BF4A575744514541B2DB36525B6F8A64A4DF','学生');
INSERT INTO "账号" VALUES(10,'S1010',X'1F400F32520EC101888D930192050B18',X'E467B95669B829EA1176AB122FB74DF0015EF02A3FA02BA1188215AA2F65531A','学生');
INSERT INTO "账号" VALUES(11,'T011',X'2BBC83E0FDC37AEE6DEE7D97A80FB1CC',X'102D81E3A597994DDEEAE98571FDC42DD119754F2FFE3EB0F1558019F215A9D1','指导教师');
INSERT INTO "账号" VALUES(12,'T012',X'65522619CC6DEB2BB13AE4FDDF4BCFF8',X'9AA6E9983B383DE9DC9F2817746B7630B01B15011A0F4E90B7C65A96C8AC5B26','指导教师');
CREATE TABLE 赛项(
 编号 INTEGER PRIMARY KEY,竞赛 INTEGER NOT NULL,届次 TEXT NOT NULL,名称 TEXT NOT NULL,
 最少人数 INTEGER NOT NULL DEFAULT 1,最多人数 INTEGER NOT NULL DEFAULT 5,限定班级 TEXT NOT NULL DEFAULT '不限',
 CHECK(typeof(最少人数)='integer' AND typeof(最多人数)='integer' AND 最少人数>=1 AND 最多人数 BETWEEN 最少人数 AND 999),
 UNIQUE(竞赛,届次,名称),FOREIGN KEY(竞赛,届次) REFERENCES 竞赛届次);
INSERT INTO "赛项" VALUES(1,1,'2026','智能感知',2,5,'不限');
INSERT INTO "赛项" VALUES(2,2,'2026','本科组',2,3,'不限');
INSERT INTO "赛项" VALUES(3,3,'2026','人工智能应用',2,5,'不限');
INSERT INTO "赛项" VALUES(4,4,'2026','智能硬件',2,3,'不限');
INSERT INTO "赛项" VALUES(5,5,'2026','智慧校园',2,5,'不限');
INSERT INTO "赛项" VALUES(6,6,'2026','视觉组',2,5,'不限');
INSERT INTO "赛项" VALUES(7,7,'2026','大数据挑战赛',2,5,'不限');
INSERT INTO "赛项" VALUES(8,8,'2026','智能算法',2,5,'不限');
INSERT INTO "赛项" VALUES(9,9,'2026','作品赛',2,5,'不限');
CREATE TABLE 队伍 (
  编号 INTEGER PRIMARY KEY,名称 TEXT NOT NULL UNIQUE
);
INSERT INTO "队伍" VALUES(1,'星图小队');
INSERT INTO "队伍" VALUES(2,'云帆');
INSERT INTO "队伍" VALUES(3,'星桥');
INSERT INTO "队伍" VALUES(4,'拓界');
INSERT INTO "队伍" VALUES(5,'同行');
INSERT INTO "队伍" VALUES(6,'知行');
INSERT INTO "队伍" VALUES(7,'格物');
INSERT INTO "队伍" VALUES(8,'望海');
INSERT INTO "队伍" VALUES(9,'砺新');
CREATE TRIGGER 账号身份 BEFORE INSERT ON 账号 WHEN NEW.岗位 IS NOT (SELECT 身份 FROM 用户 WHERE 编号=NEW.用户)
 BEGIN SELECT RAISE(ABORT,'账号与身份不一致'); END;
CREATE UNIQUE INDEX 报名作品 ON 作品(报名,编号);
CREATE UNIQUE INDEX 单队长 ON 成员(队伍) WHERE 角色='队长';
CREATE INDEX 指导查询 ON 指导指派(教师,报名);
CREATE INDEX 成员查询 ON 成员(学生,队伍);
CREATE INDEX 历史查询 ON 状态历史(报名,编号);
CREATE TRIGGER 初始日志 AFTER INSERT ON 报名 BEGIN INSERT INTO 状态历史(报名,状态) VALUES(NEW.编号,NEW.状态); END;
CREATE TRIGGER 变更日志 AFTER UPDATE OF 状态 ON 报名 BEGIN INSERT INTO 状态历史(报名,状态) VALUES(NEW.编号,NEW.状态); END;
CREATE INDEX 申报时间线 ON 申报历史(报名,编号);
CREATE INDEX 教师待审 ON 报名(主导师,状态);
CREATE INDEX 赛项项目 ON 报名(赛项,状态);
CREATE UNIQUE INDEX 在办申请 ON 实践申请(奖项) WHERE 状态<>'已退回';
CREATE UNIQUE INDEX 每项成果在办 ON 实践申请(成果标识) WHERE 状态='待审核';
CREATE UNIQUE INDEX 每项成果一次 ON 实践申请(成果标识) WHERE 状态='已认定';
CREATE VIEW 参赛项目 AS
 SELECT b.编号 AS 报名,b.项目名称,b.简介,b.状态,b.队伍,t.名称 AS 队名,b.赛项,e.名称 AS 赛项名称,
 e.竞赛,c.名称 AS 竞赛名称,c.级别,l.名称 AS 级别名称,c.学科类别,c.推免类别,c.官网链接,
 c.主办单位,c.推免说明,c.参赛对象要求,c.竞赛简介,c.参赛指引,e.届次,d.截止时间,b.主导师,u.姓名 AS 导师姓名,
 a.编号 AS 奖项,a.奖等,CASE WHEN b.状态 IN ('草稿','待审核','已退回') THEN b.状态 ELSE '已通过' END AS 审核状态,
 COALESCE(a.奖等,CASE WHEN b.状态 IN ('未获奖','已归档') THEN '未获奖' ELSE '待公布' END) AS 最终结果
 FROM 报名 b JOIN 队伍 t ON b.队伍=t.编号 JOIN 赛项 e ON b.赛项=e.编号
 JOIN 竞赛 c ON c.编号=e.竞赛 JOIN 竞赛届次 d ON d.竞赛=e.竞赛 AND d.届次=e.届次
 JOIN 竞赛级别 l ON l.编号=c.级别
 JOIN 用户 u ON u.编号=b.主导师 LEFT JOIN 奖项 a ON a.报名=b.编号;
CREATE VIEW 评审进度 AS
 SELECT b.编号 AS 报名,b.状态,count(t.编号) AS 指派人数,count(r.编号) AS 已评人数,round(avg(r.得分),2) AS 当前均分
 FROM 报名 b LEFT JOIN 专家任务 t ON b.编号=t.报名 LEFT JOIN 评审 r ON r.任务=t.编号 GROUP BY b.编号;
CREATE VIEW 学分认定 AS
 SELECT x.编号 AS 申请,x.成果标识,a.报名,x.奖项,f.学生,x.规则,r.学分 AS 标准,f.百分值/100.0 AS 核定学分
 FROM 实践申请 x JOIN 实践分配 f ON x.编号=f.申请 JOIN 奖项 a ON x.奖项=a.编号
 JOIN 认定规则 r ON r.编号=x.规则 WHERE x.状态='已认定';
CREATE VIEW 作品版本 AS
 SELECT 报名, 编号 AS 作品, ROW_NUMBER() OVER(PARTITION BY 报名 ORDER BY 编号) AS 版本, 名称, 说明 FROM 作品;
CREATE VIEW 学生参赛履历 AS
 SELECT m.学生,u.姓名,p.报名,p.项目名称,c.名称 AS 竞赛,p.届次,m.角色,p.最终结果
 FROM 参赛项目 p JOIN 成员 m ON m.队伍=p.队伍 JOIN 用户 u ON u.编号=m.学生
 JOIN 竞赛 c ON c.编号=p.竞赛 WHERE p.审核状态='已通过';
CREATE VIEW 届次统计 AS
 SELECT c.名称 AS 竞赛,d.届次,count(p.报名) AS 参赛项目数,count(a.编号) AS 获奖项目数
 FROM 竞赛届次 d JOIN 竞赛 c ON c.编号=d.竞赛
 LEFT JOIN 参赛项目 p ON p.竞赛=d.竞赛 AND p.届次=d.届次 AND p.审核状态='已通过'
 LEFT JOIN 奖项 a ON a.报名=p.报名 GROUP BY d.竞赛,d.届次;
CREATE VIEW 届次占用 AS
 SELECT b.编号 AS 报名,b.队伍,e.竞赛,e.届次,m.学生 FROM 报名 b JOIN 赛项 e ON e.编号=b.赛项 JOIN 成员 m ON m.队伍=b.队伍;
CREATE TRIGGER 报名资格 BEFORE INSERT ON 报名 BEGIN
 SELECT CASE WHEN NEW.状态<>'草稿' OR NEW.主导师 IS NULL OR length(trim(coalesce(NEW.项目名称,'')))=0
 OR length(trim(coalesce(NEW.简介,'')))=0 OR NOT EXISTS(SELECT 1 FROM 成员 WHERE 队伍=NEW.队伍 AND 角色='队长')
 THEN RAISE(ABORT,'草稿须有队长、主导师、名称和简介') END;
 SELECT CASE WHEN EXISTS(SELECT 1 FROM 赛项 e JOIN 竞赛届次 d USING(竞赛,届次)
 WHERE e.编号=NEW.赛项 AND d.截止时间<datetime('now','localtime')) THEN RAISE(ABORT,'本届申报已截止') END;
 SELECT CASE WHEN EXISTS(SELECT 1 FROM 届次占用 o JOIN 赛项 e ON e.编号=NEW.赛项 AND e.竞赛=o.竞赛 AND e.届次=o.届次
 JOIN 成员 m ON m.队伍=NEW.队伍 AND m.学生=o.学生) THEN RAISE(ABORT,'成员已加入本届其他项目') END;
END;
CREATE TRIGGER 新队员资格 BEFORE INSERT ON 成员 WHEN EXISTS(
 SELECT 1 FROM 参赛项目 p JOIN 届次占用 o ON p.竞赛=o.竞赛 AND p.届次=o.届次
 WHERE p.队伍=NEW.队伍 AND o.学生=NEW.学生) BEGIN SELECT RAISE(ABORT,'学生已加入本届其他项目'); END;
CREATE TRIGGER 固定届次标识 BEFORE UPDATE OF 竞赛,届次 ON 竞赛届次
 BEGIN SELECT RAISE(ABORT,'届次标识不可改写'); END;
CREATE TRIGGER 固定项目赛项 BEFORE UPDATE OF 赛项,队伍 ON 报名
 BEGIN SELECT RAISE(ABORT,'项目的队伍与赛项不可改写'); END;
CREATE TRIGGER 固定赛项届次 BEFORE UPDATE OF 竞赛,届次 ON 赛项
 BEGIN SELECT RAISE(ABORT,'赛项所属届次不可改写'); END;
CREATE VIEW 冻结名单 AS
 SELECT p.队伍 FROM 参赛项目 p JOIN 竞赛届次 d USING(竞赛,届次)
 WHERE p.审核状态 NOT IN ('草稿','已退回') OR d.截止时间<datetime('now','localtime');
CREATE TRIGGER 锁定名册新增 BEFORE INSERT ON 成员 WHEN NEW.队伍 IN (SELECT 队伍 FROM 冻结名单)
 BEGIN SELECT RAISE(ABORT,'名单已冻结或已截止'); END;
CREATE TRIGGER 锁定名册删除 BEFORE DELETE ON 成员 WHEN OLD.队伍 IN (SELECT 队伍 FROM 冻结名单)
 OR (OLD.角色='队长' AND EXISTS(SELECT 1 FROM 报名 WHERE 队伍=OLD.队伍))
 BEGIN SELECT RAISE(ABORT,'不能移除队长或已冻结的成员'); END;
CREATE TRIGGER 固定成员标识 BEFORE UPDATE ON 成员
 BEGIN SELECT RAISE(ABORT,'请通过项目成员增删操作维护名单'); END;
CREATE TRIGGER 锁定申报内容 BEFORE UPDATE OF 项目名称,简介 ON 报名 WHEN
 OLD.状态 NOT IN ('草稿','已退回') OR OLD.队伍 IN (SELECT 队伍 FROM 冻结名单)
 BEGIN SELECT RAISE(ABORT,'已提交或截止，不能修改申报内容'); END;
CREATE TRIGGER 锁定主导师 BEFORE UPDATE OF 主导师 ON 报名 WHEN
 OLD.状态 NOT IN ('草稿','已退回','待审核') OR (OLD.状态='待审核' AND OLD.主导师 IS NOT NULL)
 BEGIN SELECT RAISE(ABORT,'提交后已确定主导师'); END;
CREATE TRIGGER 核实申报操作者 BEFORE INSERT ON 申报历史 WHEN NOT EXISTS(
 SELECT 1 FROM 报名 b WHERE b.编号=NEW.报名 AND (
 (NEW.动作 IN ('退回','通过') AND NEW.操作者=b.主导师 AND b.状态='待审核') OR
 (NEW.动作 IN ('提交','撤回') AND EXISTS(SELECT 1 FROM 成员 m WHERE m.队伍=b.队伍 AND m.角色='队长' AND m.学生=NEW.操作者))))
 BEGIN SELECT RAISE(ABORT,'申报操作人与项目不匹配'); END;
CREATE TRIGGER 流程检查 BEFORE UPDATE OF 状态 ON 报名 WHEN NOT (
 (OLD.状态='待审核' AND NEW.状态='草稿') OR
 (OLD.状态 IN ('草稿','已退回') AND NEW.状态='待审核' AND NEW.主导师 IS NOT NULL AND EXISTS(
 SELECT 1 FROM 赛项 e JOIN 竞赛届次 d USING(竞赛,届次) WHERE e.编号=NEW.赛项 AND d.截止时间>=datetime('now','localtime'))) OR
 (OLD.状态='待审核' AND NEW.状态 IN ('备赛中','已退回') AND NEW.主导师 IS NOT NULL) OR
 (OLD.状态='备赛中' AND NEW.状态='已提交' AND EXISTS(SELECT 1 FROM 作品 JOIN 提交材料 ON 作品.编号=提交材料.作品 WHERE 报名=NEW.编号 AND 分类='作品')) OR
 (OLD.状态='已提交' AND NEW.状态='已评审' AND EXISTS(SELECT 1 FROM 评审 WHERE 报名=NEW.编号)) OR
 (OLD.状态='已评审' AND NEW.状态='已获奖' AND EXISTS(SELECT 1 FROM 奖项 WHERE 报名=NEW.编号)) OR
 (OLD.状态='已评审' AND NEW.状态='未获奖') OR
 (OLD.状态='未获奖' AND NEW.状态='已获奖' AND EXISTS(SELECT 1 FROM 奖项 WHERE 报名=NEW.编号)) OR
 (OLD.状态='已获奖' AND NEW.状态='未获奖' AND NOT EXISTS(SELECT 1 FROM 奖项 WHERE 报名=NEW.编号)) OR
 (OLD.状态 IN ('已获奖','未获奖') AND NEW.状态='已归档' AND (OLD.状态='未获奖' OR EXISTS(SELECT 1 FROM 奖项 JOIN 证书 ON 证书.奖项=奖项.编号 WHERE 报名=NEW.编号)))
) BEGIN SELECT RAISE(ABORT,'阶段或前置条件不符合要求'); END;
CREATE TRIGGER 评审齐备 BEFORE UPDATE OF 状态 ON 报名
 WHEN NEW.状态='已评审' AND EXISTS(SELECT 1 FROM 评审进度 WHERE 报名=NEW.编号 AND 已评人数<指派人数)
 BEGIN SELECT RAISE(ABORT,'仍有教师未评审'); END;
CREATE TRIGGER 锁定作品 BEFORE INSERT ON 作品
 WHEN EXISTS(SELECT 1 FROM 专家任务 WHERE 报名=NEW.报名)
 BEGIN SELECT RAISE(ABORT,'已开始评审，作品版本已锁定'); END;
CREATE TRIGGER 核对评审作品 BEFORE INSERT ON 评审
 WHEN NEW.作品 IS NOT (SELECT MAX(编号) FROM 作品 WHERE 报名=NEW.报名)
 BEGIN SELECT RAISE(ABORT,'请选择当前作品版本'); END;
CREATE TRIGGER 队伍资格 BEFORE UPDATE OF 状态 ON 报名 WHEN NEW.状态 IN ('待审核','备赛中')
 AND NOT EXISTS(SELECT 1 FROM 赛项 e WHERE e.编号=NEW.赛项 AND
 (SELECT count(*) FROM 成员 WHERE 队伍=NEW.队伍) BETWEEN e.最少人数 AND e.最多人数
 AND NOT EXISTS(SELECT 1 FROM 成员 m JOIN 学生 s ON s.编号=m.学生 WHERE m.队伍=NEW.队伍 AND e.限定班级 NOT IN ('不限',s.班级)))
 BEGIN SELECT RAISE(ABORT,'人数或班级不符合赛项资格'); END;
CREATE TRIGGER 奖项资格 BEFORE INSERT ON 奖项 WHEN EXISTS(
 SELECT 1 FROM 报名 WHERE 编号=NEW.报名 AND 状态 NOT IN ('已评审','已获奖','未获奖'))
 BEGIN SELECT RAISE(ABORT,'须先完成评审'); END;
CREATE TRIGGER 回避导师 BEFORE INSERT ON 专家任务 WHEN
 EXISTS(SELECT 1 FROM 指导指派 WHERE 报名=NEW.报名 AND 教师=NEW.教师)
 OR EXISTS(SELECT 1 FROM 报名 WHERE 编号=NEW.报名 AND 主导师=NEW.教师)
 BEGIN SELECT RAISE(ABORT,'导师必须回避'); END;
CREATE TRIGGER 核实任务 BEFORE INSERT ON 专家任务 WHEN
 (SELECT 状态 FROM 报名 WHERE 编号=NEW.报名)<>'已提交'
 OR NEW.作品 IS NOT (SELECT max(编号) FROM 作品 WHERE 报名=NEW.报名)
 OR EXISTS(SELECT 1 FROM 评审 WHERE 报名=NEW.报名)
 BEGIN SELECT RAISE(ABORT,'作品或专家名单已锁定'); END;
CREATE TRIGGER 锁定指导 BEFORE INSERT ON 指导指派 WHEN EXISTS(SELECT 1 FROM 专家任务 WHERE 报名=NEW.报名)
 BEGIN SELECT RAISE(ABORT,'评审分配后不可调整导师'); END;
CREATE TRIGGER 评委身份 BEFORE INSERT ON 评审 WHEN NOT EXISTS(
 SELECT 1 FROM 专家任务 WHERE 编号=NEW.任务 AND 报名=NEW.报名 AND 作品=NEW.作品)
 BEGIN SELECT RAISE(ABORT,'评审与任务不符'); END;
CREATE TRIGGER 评审完成 AFTER INSERT ON 评审 WHEN
 NOT EXISTS(SELECT 1 FROM 评审进度 WHERE 报名=NEW.报名 AND 指派人数>已评人数)
 BEGIN UPDATE 报名 SET 状态='已评审' WHERE 编号=NEW.报名; END;
CREATE TRIGGER 归档齐备 BEFORE UPDATE OF 状态 ON 报名 WHEN NEW.状态='已归档'
 AND (SELECT count(*) FROM 提交材料 WHERE 作品=(SELECT max(编号) FROM 作品 WHERE 报名=NEW.编号))<>3
 BEGIN SELECT RAISE(ABORT,'请补齐最新作品、参赛报告和答辩材料'); END;
CREATE TRIGGER 申请资格 BEFORE INSERT ON 实践申请 WHEN NEW.状态<>'待审核' OR NOT EXISTS(
 SELECT 1 FROM 参赛项目 p JOIN 成员 m ON m.队伍=p.队伍 JOIN 证书 z ON z.奖项=p.奖项
 JOIN 认定规则 r ON r.级别=p.级别 AND r.奖等=p.奖等
 WHERE p.奖项=NEW.奖项 AND r.编号=NEW.规则 AND m.学生=NEW.申请人 AND m.角色='队长')
 OR EXISTS(SELECT 1 FROM 实践申请 x JOIN 认定规则 r ON r.编号=x.规则
 WHERE x.成果标识=NEW.成果标识 AND x.状态='已认定' AND (r.学分>=(SELECT 学分 FROM 认定规则 WHERE 编号=NEW.规则)
 OR NOT EXISTS(SELECT 1 FROM 实践分配 WHERE 申请=x.编号 AND 学生=NEW.申请人)))
 BEGIN SELECT RAISE(ABORT,'需队长、证书、对应规则且同一成果只认最高值'); END;
CREATE TRIGGER 分配资格 BEFORE INSERT ON 实践分配 WHEN NOT EXISTS(
 SELECT 1 FROM 实践申请 x JOIN 参赛项目 p ON p.奖项=x.奖项 JOIN 成员 m ON m.队伍=p.队伍
 WHERE x.编号=NEW.申请 AND x.状态='待审核' AND m.学生=NEW.学生)
 BEGIN SELECT RAISE(ABORT,'分配对象须为本队成员'); END;
CREATE TRIGGER 固定分配 BEFORE UPDATE ON 实践分配 BEGIN SELECT RAISE(ABORT,'请退回并重新申请'); END;
CREATE TRIGGER 保留分配 BEFORE DELETE ON 实践分配 BEGIN SELECT RAISE(ABORT,'请保留分配记录'); END;
CREATE TRIGGER 核定实践分 BEFORE UPDATE OF 状态 ON 实践申请 WHEN NEW.状态='已认定' AND (
 OLD.状态<>'待审核' OR NOT EXISTS(SELECT 1 FROM 账号 WHERE 用户=NEW.审核人 AND 岗位='竞赛办')
 OR NOT EXISTS(SELECT 1 FROM 证书 WHERE 奖项=NEW.奖项)
 OR (SELECT sum(百分值) FROM 实践分配 WHERE 申请=NEW.编号) IS NOT (SELECT 学分*100 FROM 认定规则 WHERE 编号=NEW.规则)
 OR (SELECT count(*) FROM 实践分配 WHERE 申请=NEW.编号)<>(SELECT count(*) FROM 成员 m JOIN 参赛项目 p ON p.队伍=m.队伍 WHERE p.奖项=NEW.奖项))
 BEGIN SELECT RAISE(ABORT,'证书、审核人、分配总额或名单不符'); END;
COMMIT;
PRAGMA user_version=5;
PRAGMA foreign_keys=ON;
