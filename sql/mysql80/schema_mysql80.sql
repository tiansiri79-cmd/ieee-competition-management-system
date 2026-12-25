SET NAMES utf8mb4;

CREATE TABLE 用户 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  姓名 VARCHAR(255) NOT NULL CHECK(CHAR_LENGTH(trim(姓名))>0),
  身份 VARCHAR(16) NOT NULL CHECK(身份 IN ('竞赛办','学生','指导教师'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 学生 (
  编号 INT PRIMARY KEY,
  学号 VARCHAR(64) COLLATE utf8mb4_0900_as_ci NOT NULL UNIQUE,
  班级 VARCHAR(255) NOT NULL CHECK(CHAR_LENGTH(trim(班级))>0),
  FOREIGN KEY (编号) REFERENCES 用户 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 教师 (
  编号 INT PRIMARY KEY,
  工号 VARCHAR(255) NOT NULL UNIQUE,
  院系 VARCHAR(255) NOT NULL CHECK(CHAR_LENGTH(trim(院系))>0),
  FOREIGN KEY (编号) REFERENCES 用户 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 竞赛级别 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  名称 VARCHAR(255) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 竞赛 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  名称 VARCHAR(255) NOT NULL UNIQUE,
  级别 INT NOT NULL,
  学科类别 VARCHAR(64) NOT NULL CHECK(学科类别 IN ('人工智能与大数据','电子与嵌入式','软件与程序设计','数学建模','网络与信息安全','智能机器人与控制','创新创业与工程综合')),
  推免类别 VARCHAR(16) NOT NULL CHECK(推免类别 IN ('I类','II类','III类','未纳入推免')),
  推免说明 TEXT NOT NULL DEFAULT (''),
  主办单位 VARCHAR(255) NOT NULL DEFAULT '',
  参赛对象要求 TEXT NOT NULL DEFAULT (''),
  竞赛简介 TEXT NOT NULL DEFAULT (''),
  官网链接 VARCHAR(2048) NOT NULL DEFAULT '' CHECK(官网链接 = '' OR 官网链接 LIKE 'https://%' OR 官网链接 LIKE 'http://%'),
  参赛指引 TEXT NOT NULL DEFAULT (''),
  FOREIGN KEY (级别) REFERENCES 竞赛级别 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 账号 (
  用户 INT PRIMARY KEY,
  登录名 VARCHAR(64) COLLATE utf8mb4_0900_as_ci NOT NULL UNIQUE,
  盐 BINARY(16) NOT NULL,
  摘要 BINARY(32) NOT NULL,
  岗位 VARCHAR(16) NOT NULL CHECK(岗位 IN ('竞赛办','学生','指导教师')),
  FOREIGN KEY (用户) REFERENCES 用户 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 竞赛届次 (
  竞赛 INT NOT NULL,
  届次 VARCHAR(64) NOT NULL CHECK(CHAR_LENGTH(trim(届次))>0),
  截止时间 DATETIME NOT NULL CHECK(截止时间 >= '1000-01-01'),
  PRIMARY KEY(竞赛,届次),
  FOREIGN KEY (竞赛) REFERENCES 竞赛 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 赛项 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  竞赛 INT NOT NULL,
  届次 VARCHAR(64) NOT NULL,
  名称 VARCHAR(255) NOT NULL,
  最少人数 INT NOT NULL DEFAULT 1,
  最多人数 INT NOT NULL DEFAULT 5,
  限定班级 VARCHAR(255) NOT NULL DEFAULT '不限',
  CHECK(最少人数>=1 AND 最多人数 BETWEEN 最少人数 AND 999),
  UNIQUE(竞赛,届次,名称),
  FOREIGN KEY (竞赛,届次) REFERENCES 竞赛届次 (竞赛,届次)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 队伍 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  名称 VARCHAR(255) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 成员 (
  队伍 INT NOT NULL,
  学生 INT NOT NULL,
  角色 VARCHAR(16) NOT NULL CHECK(角色 IN ('队长','队员')),
  PRIMARY KEY(队伍,学生),
  队长队伍 INT GENERATED ALWAYS AS (CASE WHEN 角色='队长' THEN 队伍 END) VIRTUAL,
  FOREIGN KEY (学生) REFERENCES 学生 (编号),
  FOREIGN KEY (队伍) REFERENCES 队伍 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 报名 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  队伍 INT NOT NULL,
  赛项 INT NOT NULL,
  状态 VARCHAR(16) NOT NULL DEFAULT '草稿',
  项目名称 VARCHAR(255) NOT NULL CHECK(CHAR_LENGTH(trim(项目名称))>0),
  简介 TEXT NOT NULL CHECK(CHAR_LENGTH(trim(简介))>0),
  主导师 INT NOT NULL,
  UNIQUE(队伍),
  FOREIGN KEY (主导师) REFERENCES 教师 (编号),
  FOREIGN KEY (赛项) REFERENCES 赛项 (编号),
  FOREIGN KEY (队伍) REFERENCES 队伍 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 指导指派 (
  报名 INT NOT NULL,
  教师 INT NOT NULL,
  PRIMARY KEY(报名,教师),
  FOREIGN KEY (教师) REFERENCES 教师 (编号),
  FOREIGN KEY (报名) REFERENCES 报名 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 备赛计划 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  报名 INT NOT NULL,
  到期日 DATE CHECK(到期日 IS NULL OR 到期日 >= '1000-01-01'),
  状态 VARCHAR(16) NOT NULL DEFAULT '进行中' CHECK(状态 IN ('进行中','已完成')),
  目标 TEXT NOT NULL CHECK(CHAR_LENGTH(trim(目标))>0),
  FOREIGN KEY (报名) REFERENCES 报名 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 训练记录 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  记录人 INT NOT NULL,
  计划 INT NOT NULL,
  内容 TEXT NOT NULL CHECK(CHAR_LENGTH(trim(内容))>0),
  记录时间 DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
  FOREIGN KEY (计划) REFERENCES 备赛计划 (编号),
  FOREIGN KEY (记录人) REFERENCES 学生 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 作品 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  报名 INT NOT NULL,
  名称 VARCHAR(255) NOT NULL CHECK(CHAR_LENGTH(trim(名称))>0),
  说明 TEXT NOT NULL CHECK(CHAR_LENGTH(trim(说明))>0),
  UNIQUE KEY 作品引用 (报名,编号),
  FOREIGN KEY (报名) REFERENCES 报名 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 提交材料 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  作品 INT NOT NULL,
  分类 VARCHAR(32) NOT NULL CHECK(分类 IN ('作品','参赛报告','答辩材料')),
  来源说明 TEXT NOT NULL,
  文件名 VARCHAR(255) NOT NULL CHECK(CHAR_LENGTH(trim(文件名))>0),
  文件 MEDIUMBLOB NOT NULL,
  提交时间 DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
  UNIQUE(作品,分类),
  FOREIGN KEY (作品) REFERENCES 作品 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 专家任务 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  报名 INT NOT NULL,
  教师 INT NOT NULL,
  作品 INT NOT NULL,
  UNIQUE(报名,教师),
  UNIQUE(编号,报名,作品),
  FOREIGN KEY (报名,作品) REFERENCES 作品 (报名,编号),
  FOREIGN KEY (教师) REFERENCES 教师 (编号),
  FOREIGN KEY (报名) REFERENCES 报名 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 评审 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  任务 INT NOT NULL UNIQUE,
  报名 INT NOT NULL,
  作品 INT NOT NULL,
  创新 INT NOT NULL CHECK(创新 BETWEEN 0 AND 100),
  技术 INT NOT NULL CHECK(技术 BETWEEN 0 AND 100),
  展示 INT NOT NULL CHECK(展示 BETWEEN 0 AND 100),
  意见 TEXT NOT NULL CHECK(CHAR_LENGTH(trim(意见))>0),
  得分 INT GENERATED ALWAYS AS ((创新*4+技术*4+展示*2+5) DIV 10) STORED,
  FOREIGN KEY (报名,作品) REFERENCES 作品 (报名,编号),
  FOREIGN KEY (任务,报名,作品) REFERENCES 专家任务 (编号,报名,作品)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 奖项 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  报名 INT NOT NULL UNIQUE,
  奖等 VARCHAR(64) NOT NULL CHECK(CHAR_LENGTH(trim(奖等))>0),
  FOREIGN KEY (报名) REFERENCES 报名 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 经费 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  报名 INT NOT NULL,
  用途 TEXT NOT NULL CHECK(CHAR_LENGTH(trim(用途))>0),
  金额分 INT NOT NULL CHECK(金额分>0),
  UNIQUE(报名,编号),
  FOREIGN KEY (报名) REFERENCES 报名 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 差旅 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  报名 INT NOT NULL,
  经费 INT NOT NULL,
  出发地 VARCHAR(255) NOT NULL CHECK(CHAR_LENGTH(trim(出发地))>0),
  目的地 VARCHAR(255) NOT NULL CHECK(CHAR_LENGTH(trim(目的地))>0),
  事由 TEXT NOT NULL CHECK(CHAR_LENGTH(trim(事由))>0),
  FOREIGN KEY (报名,经费) REFERENCES 经费 (报名,编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 证书 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  奖项 INT NOT NULL,
  证书号 VARCHAR(255) NOT NULL UNIQUE,
  文件名 VARCHAR(255) NOT NULL CHECK(CHAR_LENGTH(trim(文件名))>0),
  文件 MEDIUMBLOB NOT NULL,
  FOREIGN KEY (奖项) REFERENCES 奖项 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 认定规则 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  级别 INT NOT NULL,
  奖等 VARCHAR(64) NOT NULL CHECK(CHAR_LENGTH(trim(奖等))>0),
  学分 INT NOT NULL CHECK(学分>0),
  UNIQUE(级别,奖等),
  FOREIGN KEY (级别) REFERENCES 竞赛级别 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 经验 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  报名 INT NOT NULL,
  作者 INT NOT NULL,
  心得 TEXT NOT NULL CHECK(CHAR_LENGTH(trim(心得))>0),
  FOREIGN KEY (作者) REFERENCES 学生 (编号),
  FOREIGN KEY (报名) REFERENCES 报名 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 状态历史 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  报名 INT NOT NULL,
  状态 VARCHAR(16) NOT NULL CHECK(CHAR_LENGTH(trim(状态))>0),
  变更时间 DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
  FOREIGN KEY (报名) REFERENCES 报名 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 申报历史 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  报名 INT NOT NULL,
  操作者 INT NOT NULL,
  动作 VARCHAR(16) NOT NULL CHECK(动作 IN ('提交','退回','通过','撤回')),
  意见 TEXT,
  办理时间 DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
  CHECK(动作<>'退回' OR (意见 IS NOT NULL AND CHAR_LENGTH(trim(意见))>0)),
  FOREIGN KEY (操作者) REFERENCES 用户 (编号),
  FOREIGN KEY (报名) REFERENCES 报名 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 实践申请 (
  编号 INT AUTO_INCREMENT PRIMARY KEY,
  奖项 INT NOT NULL,
  申请人 INT NOT NULL,
  规则 INT NOT NULL,
  成果标识 VARCHAR(80) NOT NULL CHECK(CHAR_LENGTH(成果标识) BETWEEN 2 AND 80),
  状态 VARCHAR(16) NOT NULL DEFAULT '待审核' CHECK(状态 IN ('待审核','已退回','已认定','已替代')),
  审核人 INT,
  意见 TEXT,
  提交时间 DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
  在办奖项 INT GENERATED ALWAYS AS (CASE WHEN 状态<>'已退回' THEN 奖项 END) VIRTUAL,
  待审成果 VARCHAR(80) GENERATED ALWAYS AS (CASE WHEN 状态='待审核' THEN 成果标识 END) VIRTUAL,
  认定成果 VARCHAR(80) GENERATED ALWAYS AS (CASE WHEN 状态='已认定' THEN 成果标识 END) VIRTUAL,
  FOREIGN KEY (审核人) REFERENCES 用户 (编号),
  FOREIGN KEY (规则) REFERENCES 认定规则 (编号),
  FOREIGN KEY (申请人) REFERENCES 学生 (编号),
  FOREIGN KEY (奖项) REFERENCES 奖项 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

CREATE TABLE 实践分配 (
  申请 INT NOT NULL,
  学生 INT NOT NULL,
  百分值 INT NOT NULL CHECK(百分值>=0),
  PRIMARY KEY(申请,学生),
  FOREIGN KEY (学生) REFERENCES 学生 (编号),
  FOREIGN KEY (申请) REFERENCES 实践申请 (编号)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_bin;

-- The parent key must already exist when 专家任务 and 评审 reference it.
ALTER TABLE 作品 RENAME INDEX 作品引用 TO 报名作品;

CREATE UNIQUE INDEX 单队长 ON 成员(队长队伍);

CREATE INDEX 指导查询 ON 指导指派(教师,报名);

CREATE INDEX 成员查询 ON 成员(学生,队伍);

CREATE INDEX 历史查询 ON 状态历史(报名,编号);

CREATE INDEX 申报时间线 ON 申报历史(报名,编号);

CREATE INDEX 教师待审 ON 报名(主导师,状态);

CREATE INDEX 赛项项目 ON 报名(赛项,状态);

CREATE UNIQUE INDEX 在办申请 ON 实践申请(在办奖项);

CREATE UNIQUE INDEX 每项成果在办 ON 实践申请(待审成果);

CREATE UNIQUE INDEX 每项成果一次 ON 实践申请(认定成果);

CREATE INDEX 竞赛分类 ON 竞赛(学科类别,推免类别);

CREATE INDEX 届次截止 ON 竞赛届次(截止时间);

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
 FROM 报名 b LEFT JOIN 专家任务 t ON b.编号=t.报名 LEFT JOIN 评审 r ON r.任务=t.编号 GROUP BY b.编号,b.状态;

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
 LEFT JOIN 奖项 a ON a.报名=p.报名 GROUP BY d.竞赛,d.届次,c.名称;

CREATE VIEW 届次占用 AS
 SELECT b.编号 AS 报名,b.队伍,e.竞赛,e.届次,m.学生 FROM 报名 b JOIN 赛项 e ON e.编号=b.赛项 JOIN 成员 m ON m.队伍=b.队伍;

CREATE VIEW 冻结名单 AS
 SELECT p.队伍 FROM 参赛项目 p JOIN 竞赛届次 d USING(竞赛,届次)
 WHERE p.审核状态 NOT IN ('草稿','已退回') OR d.截止时间<NOW();

DELIMITER $$

CREATE TRIGGER 账号身份 BEFORE INSERT ON 账号 FOR EACH ROW
BEGIN
  IF (NOT (NEW.岗位 <=> (SELECT 身份 FROM 用户 WHERE 编号=NEW.用户))) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '账号与身份不一致';
  END IF;
END$$

CREATE TRIGGER 初始日志 AFTER INSERT ON 报名 FOR EACH ROW
BEGIN
  INSERT INTO 状态历史(报名,状态) VALUES(NEW.编号,NEW.状态);
END$$

CREATE TRIGGER 变更日志 AFTER UPDATE ON 报名 FOR EACH ROW
BEGIN
  IF (NOT (OLD.状态 <=> NEW.状态)) THEN
    INSERT INTO 状态历史(报名,状态) VALUES(NEW.编号,NEW.状态);
  END IF;
END$$

CREATE TRIGGER 报名资格 BEFORE INSERT ON 报名 FOR EACH ROW
BEGIN
  IF NEW.状态<>'草稿' OR NEW.主导师 IS NULL OR CHAR_LENGTH(trim(coalesce(NEW.项目名称,'')))=0
      OR CHAR_LENGTH(trim(coalesce(NEW.简介,'')))=0 OR NOT EXISTS(SELECT 1 FROM 成员 WHERE 队伍=NEW.队伍 AND 角色='队长')
  THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '草稿须有队长、主导师、名称和简介';
  END IF;
  IF EXISTS(SELECT 1 FROM 赛项 e JOIN 竞赛届次 d USING(竞赛,届次)
      WHERE e.编号=NEW.赛项 AND d.截止时间<NOW()) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '本届申报已截止';
  END IF;
  IF EXISTS(SELECT 1 FROM 届次占用 o JOIN 赛项 e ON e.编号=NEW.赛项 AND e.竞赛=o.竞赛 AND e.届次=o.届次
      JOIN 成员 m ON m.队伍=NEW.队伍 AND m.学生=o.学生) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '成员已加入本届其他项目';
  END IF;
END$$

CREATE TRIGGER 新队员资格 BEFORE INSERT ON 成员 FOR EACH ROW
BEGIN
  IF (EXISTS(
      SELECT 1 FROM 参赛项目 p JOIN 届次占用 o ON p.竞赛=o.竞赛 AND p.届次=o.届次
      WHERE p.队伍=NEW.队伍 AND o.学生=NEW.学生)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '学生已加入本届其他项目';
  END IF;
END$$

CREATE TRIGGER 固定届次标识 BEFORE UPDATE ON 竞赛届次 FOR EACH ROW
BEGIN
  IF (NOT (OLD.竞赛 <=> NEW.竞赛) OR NOT (OLD.届次 <=> NEW.届次)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '届次标识不可改写';
  END IF;
END$$

CREATE TRIGGER 固定项目赛项 BEFORE UPDATE ON 报名 FOR EACH ROW
BEGIN
  IF (NOT (OLD.赛项 <=> NEW.赛项) OR NOT (OLD.队伍 <=> NEW.队伍)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '项目的队伍与赛项不可改写';
  END IF;
END$$

CREATE TRIGGER 固定赛项届次 BEFORE UPDATE ON 赛项 FOR EACH ROW
BEGIN
  IF (NOT (OLD.竞赛 <=> NEW.竞赛) OR NOT (OLD.届次 <=> NEW.届次)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '赛项所属届次不可改写';
  END IF;
END$$

CREATE TRIGGER 锁定名册新增 BEFORE INSERT ON 成员 FOR EACH ROW
BEGIN
  IF (NEW.队伍 IN (SELECT 队伍 FROM 冻结名单)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '名单已冻结或已截止';
  END IF;
END$$

CREATE TRIGGER 锁定名册删除 BEFORE DELETE ON 成员 FOR EACH ROW
BEGIN
  IF (OLD.队伍 IN (SELECT 队伍 FROM 冻结名单)
      OR (OLD.角色='队长' AND EXISTS(SELECT 1 FROM 报名 WHERE 队伍=OLD.队伍))) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '不能移除队长或已冻结的成员';
  END IF;
END$$

CREATE TRIGGER 固定成员标识 BEFORE UPDATE ON 成员 FOR EACH ROW
BEGIN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '请通过项目成员增删操作维护名单';
END$$

CREATE TRIGGER 锁定申报内容 BEFORE UPDATE ON 报名 FOR EACH ROW
BEGIN
  IF (NOT (OLD.项目名称 <=> NEW.项目名称) OR NOT (OLD.简介 <=> NEW.简介)) AND (OLD.状态 NOT IN ('草稿','已退回') OR OLD.队伍 IN (SELECT 队伍 FROM 冻结名单)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '已提交或截止，不能修改申报内容';
  END IF;
END$$

CREATE TRIGGER 锁定主导师 BEFORE UPDATE ON 报名 FOR EACH ROW
BEGIN
  IF (NOT (OLD.主导师 <=> NEW.主导师)) AND (OLD.状态 NOT IN ('草稿','已退回','待审核') OR (OLD.状态='待审核' AND OLD.主导师 IS NOT NULL)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '提交后已确定主导师';
  END IF;
END$$

CREATE TRIGGER 核实申报操作者 BEFORE INSERT ON 申报历史 FOR EACH ROW
BEGIN
  IF (NOT EXISTS(
      SELECT 1 FROM 报名 b WHERE b.编号=NEW.报名 AND (
      (NEW.动作 IN ('退回','通过') AND NEW.操作者=b.主导师 AND b.状态='待审核') OR
      (NEW.动作 IN ('提交','撤回') AND EXISTS(SELECT 1 FROM 成员 m WHERE m.队伍=b.队伍 AND m.角色='队长' AND m.学生=NEW.操作者))))) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '申报操作人与项目不匹配';
  END IF;
END$$

CREATE TRIGGER 流程检查 BEFORE UPDATE ON 报名 FOR EACH ROW
BEGIN
  IF (NOT (OLD.状态 <=> NEW.状态)) AND (NOT (
      (OLD.状态='待审核' AND NEW.状态='草稿') OR
      (OLD.状态 IN ('草稿','已退回') AND NEW.状态='待审核' AND NEW.主导师 IS NOT NULL AND EXISTS(
      SELECT 1 FROM 赛项 e JOIN 竞赛届次 d USING(竞赛,届次) WHERE e.编号=NEW.赛项 AND d.截止时间>=NOW())) OR
      (OLD.状态='待审核' AND NEW.状态 IN ('备赛中','已退回') AND NEW.主导师 IS NOT NULL) OR
      (OLD.状态='备赛中' AND NEW.状态='已提交' AND EXISTS(SELECT 1 FROM 作品 JOIN 提交材料 ON 作品.编号=提交材料.作品 WHERE 报名=NEW.编号 AND 分类='作品')) OR
      (OLD.状态='已提交' AND NEW.状态='已评审' AND EXISTS(SELECT 1 FROM 评审 WHERE 报名=NEW.编号)) OR
      (OLD.状态='已评审' AND NEW.状态='已获奖' AND EXISTS(SELECT 1 FROM 奖项 WHERE 报名=NEW.编号)) OR
      (OLD.状态='已评审' AND NEW.状态='未获奖') OR
      (OLD.状态='未获奖' AND NEW.状态='已获奖' AND EXISTS(SELECT 1 FROM 奖项 WHERE 报名=NEW.编号)) OR
      (OLD.状态='已获奖' AND NEW.状态='未获奖' AND NOT EXISTS(SELECT 1 FROM 奖项 WHERE 报名=NEW.编号)) OR
      (OLD.状态 IN ('已获奖','未获奖') AND NEW.状态='已归档' AND (OLD.状态='未获奖' OR EXISTS(SELECT 1 FROM 奖项 JOIN 证书 ON 证书.奖项=奖项.编号 WHERE 报名=NEW.编号)))
  )) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '阶段或前置条件不符合要求';
  END IF;
END$$

CREATE TRIGGER 评审齐备 BEFORE UPDATE ON 报名 FOR EACH ROW
BEGIN
  IF (NOT (OLD.状态 <=> NEW.状态)) AND (NEW.状态='已评审' AND EXISTS(SELECT 1 FROM 评审进度 WHERE 报名=NEW.编号 AND 已评人数<指派人数)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '仍有教师未评审';
  END IF;
END$$

CREATE TRIGGER 锁定作品 BEFORE INSERT ON 作品 FOR EACH ROW
BEGIN
  IF (EXISTS(SELECT 1 FROM 专家任务 WHERE 报名=NEW.报名)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '已开始评审，作品版本已锁定';
  END IF;
END$$

CREATE TRIGGER 核对评审作品 BEFORE INSERT ON 评审 FOR EACH ROW
BEGIN
  IF (NOT (NEW.作品 <=> (SELECT MAX(编号) FROM 作品 WHERE 报名=NEW.报名))) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '请选择当前作品版本';
  END IF;
END$$

CREATE TRIGGER 队伍资格 BEFORE UPDATE ON 报名 FOR EACH ROW
BEGIN
  IF (NOT (OLD.状态 <=> NEW.状态)) AND (NEW.状态 IN ('待审核','备赛中')
      AND NOT EXISTS(SELECT 1 FROM 赛项 e WHERE e.编号=NEW.赛项 AND
      (SELECT count(*) FROM 成员 WHERE 队伍=NEW.队伍) BETWEEN e.最少人数 AND e.最多人数
      AND NOT EXISTS(SELECT 1 FROM 成员 m JOIN 学生 s ON s.编号=m.学生 WHERE m.队伍=NEW.队伍 AND e.限定班级 NOT IN ('不限',s.班级)))) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '人数或班级不符合赛项资格';
  END IF;
END$$

CREATE TRIGGER 奖项资格 BEFORE INSERT ON 奖项 FOR EACH ROW
BEGIN
  IF (EXISTS(
      SELECT 1 FROM 报名 WHERE 编号=NEW.报名 AND 状态 NOT IN ('已评审','已获奖','未获奖'))) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '须先完成评审';
  END IF;
END$$

CREATE TRIGGER 回避导师 BEFORE INSERT ON 专家任务 FOR EACH ROW
BEGIN
  IF (EXISTS(SELECT 1 FROM 指导指派 WHERE 报名=NEW.报名 AND 教师=NEW.教师)
      OR EXISTS(SELECT 1 FROM 报名 WHERE 编号=NEW.报名 AND 主导师=NEW.教师)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '导师必须回避';
  END IF;
END$$

CREATE TRIGGER 核实任务 BEFORE INSERT ON 专家任务 FOR EACH ROW
BEGIN
  IF ((SELECT 状态 FROM 报名 WHERE 编号=NEW.报名)<>'已提交'
      OR NOT (NEW.作品 <=> (SELECT max(编号) FROM 作品 WHERE 报名=NEW.报名))
      OR EXISTS(SELECT 1 FROM 评审 WHERE 报名=NEW.报名)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '作品或专家名单已锁定';
  END IF;
END$$

CREATE TRIGGER 锁定指导 BEFORE INSERT ON 指导指派 FOR EACH ROW
BEGIN
  IF (EXISTS(SELECT 1 FROM 专家任务 WHERE 报名=NEW.报名)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '评审分配后不可调整导师';
  END IF;
END$$

CREATE TRIGGER 评委身份 BEFORE INSERT ON 评审 FOR EACH ROW
BEGIN
  IF (NOT EXISTS(
      SELECT 1 FROM 专家任务 WHERE 编号=NEW.任务 AND 报名=NEW.报名 AND 作品=NEW.作品)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '评审与任务不符';
  END IF;
END$$

CREATE TRIGGER 评审完成 AFTER INSERT ON 评审 FOR EACH ROW
BEGIN
  IF (NOT EXISTS(SELECT 1 FROM 评审进度 WHERE 报名=NEW.报名 AND 指派人数>已评人数)) THEN
    UPDATE 报名 SET 状态='已评审' WHERE 编号=NEW.报名;
  END IF;
END$$

CREATE TRIGGER 归档齐备 BEFORE UPDATE ON 报名 FOR EACH ROW
BEGIN
  IF (NOT (OLD.状态 <=> NEW.状态)) AND (NEW.状态='已归档'
      AND (SELECT count(*) FROM 提交材料 WHERE 作品=(SELECT max(编号) FROM 作品 WHERE 报名=NEW.编号))<>3) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '请补齐最新作品、参赛报告和答辩材料';
  END IF;
END$$

CREATE TRIGGER 申请资格 BEFORE INSERT ON 实践申请 FOR EACH ROW
BEGIN
  IF (NEW.状态<>'待审核' OR NOT EXISTS(
      SELECT 1 FROM 参赛项目 p JOIN 成员 m ON m.队伍=p.队伍 JOIN 证书 z ON z.奖项=p.奖项
      JOIN 认定规则 r ON r.级别=p.级别 AND r.奖等=p.奖等
      WHERE p.奖项=NEW.奖项 AND r.编号=NEW.规则 AND m.学生=NEW.申请人 AND m.角色='队长')
      OR EXISTS(SELECT 1 FROM 实践申请 x JOIN 认定规则 r ON r.编号=x.规则
      WHERE x.成果标识=NEW.成果标识 AND x.状态='已认定' AND (r.学分>=(SELECT 学分 FROM 认定规则 WHERE 编号=NEW.规则)
      OR NOT EXISTS(SELECT 1 FROM 实践分配 WHERE 申请=x.编号 AND 学生=NEW.申请人)))) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '需队长、证书、对应规则且同一成果只认最高值';
  END IF;
END$$

CREATE TRIGGER 分配资格 BEFORE INSERT ON 实践分配 FOR EACH ROW
BEGIN
  IF (NOT EXISTS(
      SELECT 1 FROM 实践申请 x JOIN 参赛项目 p ON p.奖项=x.奖项 JOIN 成员 m ON m.队伍=p.队伍
      WHERE x.编号=NEW.申请 AND x.状态='待审核' AND m.学生=NEW.学生)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '分配对象须为本队成员';
  END IF;
END$$

CREATE TRIGGER 固定分配 BEFORE UPDATE ON 实践分配 FOR EACH ROW
BEGIN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '请退回并重新申请';
END$$

CREATE TRIGGER 保留分配 BEFORE DELETE ON 实践分配 FOR EACH ROW
BEGIN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '请保留分配记录';
END$$

CREATE TRIGGER 核定实践分 BEFORE UPDATE ON 实践申请 FOR EACH ROW
BEGIN
  IF (NOT (OLD.状态 <=> NEW.状态)) AND (NEW.状态='已认定' AND (
      OLD.状态<>'待审核' OR NOT EXISTS(SELECT 1 FROM 账号 WHERE 用户=NEW.审核人 AND 岗位='竞赛办')
      OR NOT EXISTS(SELECT 1 FROM 证书 WHERE 奖项=NEW.奖项)
      OR NOT ((SELECT sum(百分值) FROM 实践分配 WHERE 申请=NEW.编号) <=> (SELECT 学分*100 FROM 认定规则 WHERE 编号=NEW.规则))
      OR (SELECT count(*) FROM 实践分配 WHERE 申请=NEW.编号)<>(SELECT count(*) FROM 成员 m JOIN 参赛项目 p ON p.队伍=m.队伍 WHERE p.奖项=NEW.奖项))) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '证书、审核人、分配总额或名单不符';
  END IF;
END$$

DELIMITER ;

DELIMITER $$

-- Caller owns the transaction. Lock the pending row before checking its predecessor.
CREATE PROCEDURE sp_review_practice_credit(
    IN p_application_id INT, IN p_reviewer_id INT,
    IN p_decision VARCHAR(16), IN p_comment TEXT
)
MODIFIES SQL DATA
SQL SECURITY INVOKER
BEGIN
    DECLARE v_key VARCHAR(80) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin;
    DECLARE v_student, v_rule, v_previous, v_old_rule INT;
    IF p_decision IS NULL OR p_decision NOT IN ('通过','退回')
       OR NOT EXISTS (SELECT 1 FROM 账号 WHERE 用户=p_reviewer_id AND 岗位='竞赛办') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '审核人或决定无效';
    END IF;

    SELECT 成果标识,申请人,规则 INTO v_key,v_student,v_rule
      FROM 实践申请 WHERE 编号=p_application_id AND 状态='待审核' FOR UPDATE;
    IF v_key IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '申请不存在或已审核';
    END IF;

    IF p_decision='退回' THEN
        UPDATE 实践申请 SET 状态='已退回',审核人=p_reviewer_id,意见=p_comment
         WHERE 编号=p_application_id;
    ELSE
        SELECT 编号,规则 INTO v_previous,v_old_rule
          FROM 实践申请 WHERE 认定成果=v_key FOR UPDATE;
        IF v_previous IS NOT NULL AND (
            (SELECT 学分 FROM 认定规则 WHERE 编号=v_old_rule) >=
            (SELECT 学分 FROM 认定规则 WHERE 编号=v_rule)
            OR NOT EXISTS (SELECT 1 FROM 实践分配 WHERE 申请=v_previous AND 学生=v_student)
        ) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '同一成果只认最高值';
        END IF;
        -- Release the previous unique key first. 核定实践分 validates the
        -- certificate and allocations; a failed statement restores both rows.
        UPDATE 实践申请
           SET 状态=IF(编号=p_application_id,'已认定','已替代'),
               审核人=IF(编号=p_application_id,p_reviewer_id,审核人),
               意见=IF(编号=p_application_id,p_comment,意见)
         WHERE 编号 IN (v_previous,p_application_id)
         ORDER BY (编号=p_application_id);
    END IF;
END$$

CREATE FUNCTION fn_student_effective_credits(p_student_id INT)
RETURNS DECIMAL(18,2)
READS SQL DATA
SQL SECURITY INVOKER
BEGIN
    RETURN (SELECT COALESCE(SUM(核定学分),0) FROM 学分认定 WHERE 学生=p_student_id);
END$$

DELIMITER ;
