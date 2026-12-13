# 统一评测入口

本页记录评测维护状态；当前写作版本以仓库主入口为准。主分支更新不代表已完成独立人工校准或模型对照；历史评测条件按各协议列出的固定提交取用，不自动改成最新 `main`。

**当前优先级：** [独立人工量规校准](human-calibration/README.md) 与 [27次技术接口检查](promptfoo/README.md) 并行；两线均完成、断言审查及条件冻结后才启动81次开发对照。日常写作不必等待校准。当前人工评审及模型接口检查未实施。

## 历史离线回归 R03（保留复现，不作为当前主协议）

在本目录使用 Python 3.9+。20 个固定中文模拟片段，无真实稿件。只给独立评审者 inputs.json 和主入口及 references，隐藏本目录其他文件。统一提示为“逐项审阅，按原编号返回 JSON 对象，每项含 location（保留全部锚点，以 + 分隔）、quote（原文连续片段）、reason（解释）、alternative（竞争解释）、revision（具体建议）、level（原文明确/推断/需人工确认）、confidence（高/中/低）、confirm（待确认点）”。冻结回答后再开放答案。保留版本、模型、日期与回答在私有目录。跨版使用相同输入和设置。

- python3 check.py --self-test 检验评分器，不能代表模型表现。
- python3 check.py answers.json > report.json 核对编号、位置、逐字证据与字段，输出分数上限和逐条参考对照。缺项计零，未知编号或格式错误拒收。
- 由独立人员按 expected-outputs/key.json 核语义，允许等义，wrong 表示典型误判。R03 每题 0 漏检或认可错误，1 泛泛质疑，2 正确定位并解释，3 再给原文证据、可信替代解释及可执行修订并填证据等级、置信度与确认点。上限不等于得分。引用错误句作批评不扣分。
- 人评保存为编号到整数的 JSON。python3 check.py answers.json scores.json previous.json 输出人评分与逐项下降。首次省略 previous.json。缺答、退步或任一人评分低于2返回非零。阈值为本地回归提醒。人工复核编造证据直接判零。全为含错片段，不能估计误报率。不要用答案生成候选答卷。

另见[历史反向测试立项计划](https://github.com/clairesmile12/12-/blob/dba333e4c50c2d4b06b1264322a82bdcea7170da/.agents/skills/empirical-paper-writing/evals/reverse-test-plan.md)。check.py 仅检查原20题。独立的[反向评测](reverse/README.md)需结合外部标注，程序运行不构成人工验收。


面板研究设计另设 [8 道开发题及独立评测协议](panel/README.md)。不混入原 R03 评分；公开开发题不是隐藏盲测，未进行独立验收。

研究创造与真实成稿另见 [公开开发试做集](evaluation-tasks/README.md)，8项公开开发题/4个来源家族，候选作答未独立评分。面板进入验证阶段，不扩展模型。公开开发题与独立留出、同会话试做与盲评对照必须分别报告；旧版、新版、无 Skill 的比较条件需冻结。未执行独立评测不得宣称通过。

面板工程诊断见 [Promptfoo 第一切片](promptfoo/README.md)：现有 P01–P08 与 R05 的结构化派生题、程序断言正反夹具、输入可见性静态审查、误拒诊断和三条件配置生成器；未安装/运行 Promptfoo，未独立学术验收。合成结果不等于自然错误拒绝率；人工量规校准与技术接口检查须先于81次对照。当前仅拟采用 Promptfoo，Inspect AI 暂缓。题目与学术运行规则不变。

## 历史记录

[首次开发基线](https://github.com/clairesmile12/12-/blob/dba333e4c50c2d4b06b1264322a82bdcea7170da/.agents/skills/empirical-paper-writing/evals/baseline.md) 与 [反向测试立项草案](https://github.com/clairesmile12/12-/blob/dba333e4c50c2d4b06b1264322a82bdcea7170da/.agents/skills/empirical-paper-writing/evals/reverse-test-plan.md) 已移出当前工作树，固定历史版本可复查；未删除题面、评分器、开发日志或任何历史提交。反向测试仍用其独立协议，不能替代当前人工校准。
