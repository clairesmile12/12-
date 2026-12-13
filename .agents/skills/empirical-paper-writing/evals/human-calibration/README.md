# 独立人工量规校准（公开入口）

2026-12-13 · 校准准备包 v1.1 · 评分协议 v0.4-draft。**材料已准备、尚无两位独立评审评分，未实施27次接口检查，81次对照不得启动。** 本目录只存公开流程、通用空白模板与离线统计工具。它不是评审包或已评分结果。

## 两条线并行，正式对照前汇合

- 人工线：分别向独立评审发修订版 reviewer-packet → 锁定两份原始评分文件与 SHA-256 → 计算分项一致率、κ及分歧 → 仲裁重要分歧、修订并记录量规版本 → 初评分锁定后才做断言独立审查（49个字段、输入可见性与45个语义局限夹具；此前9个为不同轮次，不合并）。
- 技术线：按 [Promptfoo 诊断入口](../promptfoo/README.md) 独立进行一次重复的27个计划调用，只核实际请求/回传、隔离、断言及行数，保留技术检查记录，不将接口结果当学术对照分数。
- 两线汇合：确认真实双评、争议解决、断言审查、技术检查；冻结完整 Skill commit、题面、量规、断言、模型配置、资料及预算。满足前置条件才生成重复对照配置。正式长稿及真实研究执行是后续验证对象，不是校准前置条件；日常论文写作可并行，记录使用的版本，不接触评分答案。
- 两位评审均需具备判断 C05 英文学术写作的能力；C15 先记录 A 再评 B。同一评审材料顺序的顺序效应不在本次校准识别范围内。

## 私人目录与保密边界

公开仓库不可存候选答卷、实际评审包、匿名映射、隐藏题或答案、真实评审表、身份信息、校准报告或 provider 凭据。将此前已交付的修订版材料保存于仓库之外的受控目录：

```
private-human-calibration/
  reviewer-packet/       # 评审材料与空白评分表，各自独立发给两位评审
  admin-only/            # 原始映射、版本、冻结量规、第二阶段答案/断言审查
  calibration-results/   # 原始评分、哈希、分歧报告、仲裁记录
```

不要依赖文件夹名或 .gitignore 作为保密措施；不要将该目录提交公开 GitHub 或提供给受测模型。实际评审时仅提供许可的公开来源/原文及本次评审包。两份原始评分不覆盖；匿名代号及评分数据仅在私人目录处理。没有真实人工数据时，所有状态仍为未实施。

## 离线分歧统计（无需 Promptfoo/npm）

保留修订版 Markdown 原始评分表。两位评审独立提交后，管理员按锁定的匿名编号与维度转录为 JSON；双人核对转录。使用 [rubric.template.json](templates/rubric.template.json) 和 [reviewer.template.json](templates/reviewer.template.json) 的通用结构，不使用示例编号充当实际任务。私人量规中的 critical 标记须在查看分歧前按“涉及实质不可接受错误判断”定义，并记录理由；未能预定的情形交由人工记录，不事后为提高一致率改变标记。NA 区分 not_applicable 与 unverifiable，未填用 null。

```sh
node agreement.cjs --self-test
node agreement.cjs /private/rubric.json /private/reviewer-a.json /private/reviewer-b.json > /private/calibration-results/agreement.json
```

程序按匿名题号和维度匹配，只用双方有0/1/2数值的维度计算原始一致率和线性加权 Cohen κ（期望分歧为零则 null）；报告分子分母、按题分层、NA及缺答；不将其合成为学术能力分数。重要分歧为：数值差≥1且涉及预先标为实质不可接受错误的维度，或双方“当前评价”类别不同。后者只作为仲裁触发，不进入一致率/κ；其他错误/过度修改标记分别列出，不替代人评。重要分歧由第三人按真实证据仲裁，保留原始记录与理由。输出带输入文件 SHA-256，不能自动签发通过或伪造校准记录；所有结果只保存私人目录。测试使用合成数据，非真实评审。

## 冻结索引

- 旧版完整仓库：e5d8dcfbb8fab63224c7573d57c0da68fa8830a0。
- 新版候选学术 Skill：613736724260f99a9127b3e734cea4357dfe3ad2；主文件 blob 07f6680c0fab8f6bc24214f77f0bea8c5f883abb。
- 校准准备基线：dba333e4c50c2d4b06b1264322a82bdcea7170da；[协议 v0.4-draft](https://github.com/clairesmile12/12-/blob/dba333e4c50c2d4b06b1264322a82bdcea7170da/.agents/skills/empirical-paper-writing/evals/evaluation-tasks/README.md)。题目与断言沿用其固定 blob。新提交仅安装校准公共工具与整理入口，不改变被测学术版本或评分协议。
- 详细执行、冻结与研究执行关仍以 [统一评分协议](../evaluation-tasks/README.md) 为准。独立评价尚未执行；不宣称已正式冻结最终量规或达到发表水平。
