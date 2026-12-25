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
