# Promptfoo 第一切片：面板事实与明确推断门槛

2026-12-13 · v0.1-draft · **工程诊断，不是独立学术验收。** 原有 P01–P08、R05 题面及学术运行文件均未修改；本切片在原题之上增加结构化回答字段，因此是派生的、带提示的任务。不能把它的分数与此前自由答题直接比较，不是隐藏题或金标准。

## 职责分层与断言强度

- 协议层参考 [Skill Creator grader](https://github.com/anthropics/skills/blob/main/skills/skill-creator/agents/grader.md) 与 [PaperBench](https://openai.com/index/paperbench/)：将可客观判定的产出拆为字段，程序检查值、类型和实际题面证据，不能仅检查关键词或合法 JSON。未复制外部代码。每题有至少一个明确错误判断的门槛。脚本中预期值公开但与生成提示分离。
- 执行层仅选 Promptfoo，拟固定为 [0.127.0](https://github.com/promptfoo/promptfoo/releases/tag/0.127.0)。[JS 外部断言](https://www.promptfoo.dev/docs/configuration/expected-outputs/javascript/)、[配置](https://www.promptfoo.dev/docs/configuration/reference/)、[缓存](https://www.promptfoo.dev/docs/configuration/caching/)为接口依据。Inspect AI 延后；本阶段不添加 CI 自动付费运行、不增加 LLM 评分器。
- 人工层：两位评审分别核对正文与字段是否一致、真正理解识别威胁、解释和最小修订是否合适、是否过度修改。结构化字段合格而正文错误仍判学术失败。自动门槛没有检查自由文本的全部语义，也不测理论原创性；强制字段与证据锚点可导致格式性失败，分开报告，不将自动通过率当作学术准确率。

|题|检查点|明确应拒绝的字段错误（举例）|
|---|---|---|
|P01|目标与简模适用性|仅因没做Hausman/GMM就判缺陷|
|P02|交错处理、事件研究|前趋势不显著等于已证明平行趋势|
|P03|省级分配、集群数、层级|用600个企业集群保证省级政策推断|
|P04|工具数、矩条件与诊断|Hansen p=.99即证明无反向因果|
|P05|分子、分母、比例及方向|10人变8人却称人数增加|
|P06|总效应、处理后控制|系数下降本身证明中介/改善总效应|
|P07|测量对象、独立核验|强行将披露研究改成真实行为研究|
|P08|非平衡与缺失机制|仅凭非平衡证明偏差，或宣称已排除|
|R05|处理、因变量、员工与员工月、系数、聚类、已报告分析|将12295行写成12295名员工；将每小时解决量写成利润；遗漏已报告替代估计器；虚报附录核验|

## 候选快照和执行方式

`prepare.cjs` 从固定旧版 e5d8dcfbb8fab63224c7573d57c0da68fa8830a0 与新版 613736724260f99a9127b3e734cea4357dfe3ad2 读取主入口及相同路径的四份面板/方法/测量/审查参考文件；核对主文件和原题 blob，记录所用文件 blob 与生成文件 SHA256。两版本采用相同的预选参考范围。**这是固定提示材料包对照，不是原生 Skill 文件路由、触发或按需加载的验证**；不能由此推断实际加载次数或整个 Skill 成本。后续如果要验证路由，应另适配真实运行环境。无 Skill 条件仅共同任务指令与材料。

三条件使用同一个模型提供者、同一字段规格和题面、相同输出预算、无联网/文件工具；选择具体版本及支持的温度、推理预算等参数，并保存实际提供者报告的模型标识。脚本默认9题×3条件×3次重复=81个计划调用，种子20261213；先做一次重复的27个计划调用用于接口检查，费用按实际 API 定价和 token 使用计算，不能保证调用次数/成功数。生成顺序有固定种子，Promptfoo 的实际调度顺序仍须检查运行记录，正式对照需确认；禁止缓存复用，失败与重试均记录。重复次数不是独立学术样本量。

### 本地执行（需完整 Git 历史）

最新选定 Promptfoo 0.127.0 要求 Node.js ^22.22.2、^24.15.0 或 >=26；本轮容器仅有 v22.16.0 且 npm DNS 不通，未安装 Promptfoo、未调用模型、未实际跑通 CLI。准备脚本的核心计划生成与断言逻辑已在 JS 环境试做，完整 Node/Git/Promptfoo 集成仍待本机检查。不要把接口草稿写成已通过测试的执行系统。

在仓库当前分支的 `.agents/skills/empirical-paper-writing/evals/promptfoo` 目录运行：

```powershell
node prepare.cjs --self-test
```

在仓库之外的私人目录建立 provider.json，选择自己的实际模型及其支持参数；不要把密钥写入 JSON、命令历史或仓库。下面只是结构示例（替换提供者 ID 后才能运行，模型参数依提供者文档）：

```json
{"id":"REPLACE_WITH_EXACT_PINNED_CHAT_PROVIDER_ID","config":{}}
```

```powershell
# 先做接口检查：一次重复，使用尚不存在的私人目录
node prepare.cjs "$HOME/mgmt-eval-smoke" "$HOME/provider.json" 20261213 1
Set-Location "$HOME/mgmt-eval-smoke"
$env:PROMPTFOO_DISABLE_TELEMETRY="1"
$env:PROMPTFOO_DISABLE_UPDATE="1"
$env:PROMPTFOO_DISABLE_SHARING="1"
$env:PROMPTFOO_DISABLE_REMOTE_GENERATION="true"
# 使用已在本机环境安全配置的模型凭据；确认费用与资料授权
npx --yes promptfoo@0.127.0 eval -c promptfooconfig.yaml --no-cache --max-concurrency 1 --repeat 1 --output results.json
```

`prepare.cjs` 生成三份提示文本、可供 Promptfoo 读取的 `promptfooconfig.yaml`（采用 JSON 兼容 YAML 表达）、断言脚本、manifest.json。模型凭据由环境变量传递；仅使用公开题面，不向模型发未授权私稿或隐藏答案。准备脚本不发模型请求。接口检查成功后返回仓库相应目录，用不同的私人输出目录将最后参数改为3，保留第一次结果。不要将生成目录或 results.json 上传公开仓库。每次保存实际 Promptfoo/Node/模型版本、运行顺序、token/成本、原始返回和失败记录；对照匿名化由管理员实施，原始结果不修改。双人公开校准先独立实施，量规未冻结前不将结果用于认证。

## 本轮断言强度试做记录

本轮在 JavaScript 环境用实际公开题面执行了 `assertions.cjs` 中 grade/selfTest 的同源函数：9个正确结构夹具被接受、237个错误/缺项/错类型/伪造或缺失证据等夹具被拒绝。另9个已知语义缺口夹具保持通过（字段正确而正文缺乏可信解释），以揭示自动断言局限。49个结构字段，非49项独立研究能力；237个变体高度同源，不是模型答卷。合计255次夹具检查，不报告模型正确率。第一次开发试做暴露了短原文锚点被长度限制误拒，已修正；这不是独立评分或 Promptfoo CLI 实测。

正式使用前由独立评审检查断言是否覆盖真正错误、是否对正确的等义答案设置不合理格式门槛、是否遗漏正文与字段冲突；以人工盲评分、逐题失败归因和实际成本作为版本决策依据。若新旧版本只差输出格式，不宣称学术质量提高。
