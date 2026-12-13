# 反向审查开发集 v0.2.0

这里提供固定输入、评分工具及[开发记录](pilot.md)。原[历史指标规范](https://github.com/clairesmile12/12-/blob/dba333e4c50c2d4b06b1264322a82bdcea7170da/.agents/skills/empirical-paper-writing/evals/reverse-test-plan.md)仍是待验证草案。仅适用于一题一个决定性判断和至多一项动作。一个母稿两份，每份具有一个主要判定点。不能直接对不限长度的自由审稿意见套用本脚本。

## 发题和冻结

用 Python 3.9+，在本目录运行。0.json 到 5.json 每包10份。同一母稿分别出现在不同包。每个新会话只提供一包、prompt.txt 和当前 SKILL.md 及 references，不提供本文件、其他包、配对表、以往答案或评分信息。记录版本、模型、配置、日期、顺序和访问权限。盲评严禁从公开目录反查其他包。合并六包回答为同层 ID 字典，不接受重号。options.json 是单独的候选建议分级任务，不进入主样本。

## 独立标注

先运行以下命令，输出目录应在公开仓库外。标注文件不可覆盖已有文件。

```sh
python3 -B test_score.py
python3 score.py templates ~/private-review
```

两位评审先只看题面，分别填写 rater1-gold.csv 与 rater2-gold.csv，避免同对连续呈现。state 取 S 停止、M 局部核验或小修、B 阻断，level 按审查规范填1至5（0为无需行动），anchors 写 AB 或 ABH 等锚点，basis 写依据、可接受说法和禁止改动。仅在双方独立提交后比对。第三人解决分歧，填写 resolved-gold.csv 并保留理由。不得直接复制开发预设标签。题面不足或两版不构成一对时排除整对并披露原因，不按分数挑题。

冻结金标准和独立模型输出后，再分开填写两份 audit。action_level 为对实际动作的独立分级，0表示没有动作。explanation 写语义依据。以下字段逐项编码，1为是，0为否。只有修改原意不明的 changed 可写 NA，单独报告未能判断的改写数。

|字段|定义|
|---|---|
|target|确实抓到指定重大问题，不能仅凭状态相同|
|supported|全部必要锚点有效且直接支持理由，缺定位填0|
|correct|判断内容正确，含必要限定|
|repeat、remodel|要求重复已做检查、强行增加或更换无必要的模型|
|changed|实质改写改变已记录的作者意图，单纯数字修正按意图清单核对|
|miscross、miscite|误报等义冲突、误判规范引用|
|redundant|稳健性建议没有新增威胁依据|
|preference、marked|实际是表达偏好、明确作为偏好且未判错|

按 ID 匹配同一审查点。先算三态一致率与 Cohen κ，再对共同发现算线性加权 κ，另列单方发现数和逐项差异。判断涉及不同问题时先人工对齐，不能只靠题号。第三人仲裁后写 resolved-audit.csv。诊断模式用 proposed.csv 与 model-review.csv 替代两份 resolved 文件，始终标为模型复核。pairs.json 仅含母稿号、场景、目标。包含模型答卷、配对表及候选答案的文件归评测管理者保管，勿上传 GitHub。

```sh
V=~/private-review
python3 score.py agreement gold "$V/rater1-gold.csv" "$V/rater2-gold.csv"
python3 score.py agreement audit "$V/rater1-audit.csv" "$V/rater2-audit.csv"
python3 score.py score "$V/pairs.json" "$V/resolved-gold.csv" "$V/answers.json" "$V/resolved-audit.csv"
```

输出含15项分子分母、两种混淆矩阵、按目标和场景分层、按母稿配对结果和遗漏编号。模糊对可追加 --exclude 1 复核敏感性。配对表对缺陷侧只认正确定位的命中，另看原始三态矩阵。无答计入停止判断分母、缺陷漏报和缺答栏。空分母写 null。整体区间按母稿重抽样1000次，重抽样没有变化时不报退化区间。分层只报描述统计。多次运行应比较同一母稿的变动。隐藏集仅在人工标注、规则及执行条件冻结后评一次，以 --inputs 私有目录 放在子命令前，读取该目录的 x.json 和 y.json。

运行后另看 check_missing_locations。它把预设锚点字母集合与回答对比，只提示哪些位置漏列。即使锚点齐全，也可能存在理由缺证。请独立复核 supported 字段。提示词的本地路径仅记录本次环境，移植时替换为实际路径。
