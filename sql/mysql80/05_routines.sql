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
