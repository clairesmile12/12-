# 经营学写作技能：下载与使用

按你使用的软件选择一种文件即可。三个文件来自同一份最新技能，保留从零选题、研究设计、论文写作、审阅、返修回复和投稿材料准备规则。

|你的使用场景|下载文件|使用方式|
|---|---|---|
|TRAE 等明确支持标准 Skill ZIP 的软件|[empirical-paper-writing-skill.zip](https://github.com/clairesmile12/12-/raw/refs/heads/main/dist/empirical-paper-writing-skill.zip)|通过软件的技能上传入口导入|
|豆包开放平台个人插件|[empirical-paper-writing-doubao.zip](https://github.com/clairesmile12/12-/raw/refs/heads/main/dist/empirical-paper-writing-doubao.zip)|按下文创建个人插件项目，再用官方 `dbx` 上传|
|豆包等软件的普通聊天或文本附件功能|[empirical-paper-writing-chat.txt](https://github.com/clairesmile12/12-/raw/refs/heads/main/dist/empirical-paper-writing-chat.txt)|上传完整 TXT，并发送启动提示词|

## 一、普通聊天使用：上传 TXT

如果你平时直接在豆包等软件中聊天，先用这一方式。

1. 下载上表的完整资料 TXT。
2. 在支持文本附件的聊天中上传它，等待软件完成解析。
3. 发送下面的提示词，并填写你的具体任务；有论文、数据或教授意见时一并提供。

```text
请把附件《经营学写作：普通对话完整资料》作为本次任务的工作规则。先判断任务深度，再按对应模块完成选题、写作、审阅、返修或投稿材料准备。只报告实际读取、核查和完成的工作；无法读取附件或缺少材料时明确说明，不编造数据、引用或结果。

我的任务是：【填写任务】
我已有的材料或条件是：【填写论文、数据、领域、时间等】
```

TXT 包含入口与全部 22 份参考模块。附件被上传不等于软件已读完全文；如果软件提示解析失败或长度受限，请按具体任务提供所需模块。普通聊天附件通常用于当前会话，不能据此判断已经安装了长期可调用的技能。

## 二、支持标准技能 ZIP 的软件

标准包的 ZIP 根目录是 `SKILL.md`，参考模块位于 `references/`。内容为 23 个 Markdown 文件，无需安装 Python 或额外执行脚本。

按照目标软件当前的官方说明打开技能上传入口，上传 `empirical-paper-writing-skill.zip`，完成该软件要求的保存或启用步骤。创建一次新任务，确认软件能够找到 `empirical-paper-writing`（经营学顶刊论文写作），再提供具体任务与材料。

可参考 [TRAE 技能文档](https://docs.trae.cn/work_skills)。原扣子编程相关文档入口现标注为 TRAE 轻量版，参见其 [技能使用说明](https://docs.coze.cn/guides_vibe_coding_skill)。请以你的账号当前可见功能为准；普通聊天的附件上传入口与技能上传入口是不同功能。

## 三、豆包个人插件：使用官方 dbx

豆包包采用官方标准协议：根目录为 `plugin.json`，技能入口位于 `skills/empirical-paper-writing/SKILL.md`，其余模块在该技能的 `references/` 内。它是纯文本技能插件，无 MCP 工具、密钥、脚本或图标。

先阅读豆包官方 [插件简介](https://open.doubao.com/document/plugin-docs-center/getting-started/what-is-plugin) 与 [开发环境和 dbx 指南](https://open.doubao.com/document/plugin-docs-center/build/prepare-dev-env-dbx-cli)，按官方步骤安装并登录 `dbx`。

### 创建并上传个人项目

1. 选一个不存在或为空的新项目目录，在其上一级运行：

   ```bash
   dbx init empirical-paper-writing-cn --source personal
   ```

2. **保留初始化生成的 `project.json`。** 下载并解压 `empirical-paper-writing-doubao.zip`，把其中的 `plugin.json` 和整个 `skills` 目录复制到新建的 `empirical-paper-writing-cn` 项目，覆盖同名分发内容。

3. 去掉初始化时生成的示例技能。在这个新项目的 `skills` 目录下，只保留本包的 `empirical-paper-writing` 技能目录，避免把示例一起上传。保留 `project.json` 及官方初始化生成的其他必要项目文件。

4. 在该项目目录运行：

   ```bash
   cd empirical-paper-writing-cn
   dbx upload
   ```

官方文档将此流程用于当前登录账号的个人自用插件，上传保存后按账号内的实际状态使用，无需应用或企业插件商店提审。请查看命令返回结果，并在对应豆包账号中确认插件可用。

豆包插件 ZIP 要通过上面的个人项目流程上传；它不适用于要求 ZIP 根目录为 `SKILL.md` 的标准技能导入框。没有 `dbx` 使用条件，或只是使用普通聊天时，采用前面的 TXT 方式即可。

## 包含范围与版本

|项目|说明|
|---|---|
|分发包版本|`0.1.0`，用于标识本次打包，不代表技能已经完成独立验收|
|打包日期|2026-12-14|
|技能来源|[`ca8c801b564ff7f2fb428e4ced11d0edfeb63e36`](https://github.com/clairesmile12/12-/commit/ca8c801b564ff7f2fb428e4ced11d0edfeb63e36)|
|核心内容|`SKILL.md` 与 22 份参考模块；各分发形式由同一来源生成|
|评测资料|评测题面、答案、历史答卷与评分脚本不进入使用包|
|平台安装验证|尚未在用户的豆包、TRAE 或其他目标账号中执行端到端安装验证|
|学术能力验证|尚未完成独立人工盲测；程序检查或开发试做不等于学术效果验证|

技能会要求区分已核查证据、推断与待确认事项，保留对不显著结果、探索性发现和材料缺失的准确表述。实际研究仍需提供真实材料并核验引用；包内方法说明不构成录用率或发表结果承诺。

仓库只维护这一组当前下载文件。后续更新沿用当前下载入口，历史版本通过提交记录追溯。
