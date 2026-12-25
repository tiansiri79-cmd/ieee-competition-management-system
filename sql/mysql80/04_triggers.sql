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
