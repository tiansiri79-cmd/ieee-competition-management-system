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
