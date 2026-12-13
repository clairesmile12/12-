# 项目入口

`main` 为经营学写作技能的唯一当前维护入口，历史版本通过提交记录追溯。

## 下载与使用

- [中文下载与安装说明](dist/README.md)：按软件入口选择标准技能包、豆包个人插件包或普通聊天资料。
- [标准技能 ZIP](https://github.com/clairesmile12/12-/raw/refs/heads/main/dist/empirical-paper-writing-skill.zip)：根级 `SKILL.md`，用于支持标准技能导入的软件。
- [豆包个人插件 ZIP](https://github.com/clairesmile12/12-/raw/refs/heads/main/dist/empirical-paper-writing-doubao.zip)：按豆包官方个人插件流程导入，使用前看安装说明。
- [普通聊天完整 TXT](https://github.com/clairesmile12/12-/raw/refs/heads/main/dist/empirical-paper-writing-chat.txt)：包含全部规则和启动提示词，供支持文本附件的软件使用。

各文件由同一份维护源自动生成，只保留当前分发版；打包检查不代表已经在目标账号安装验证。重建方式与来源哈希见 [打包脚本](maintenance/build_distribution.py) 和 [分发清单](dist/manifest.json)。

## 维护与项目

- [经营学顶刊论文写作（唯一当前 Skill 入口）](.agents/skills/empirical-paper-writing/SKILL.md)
  - [最新改进与开发检查记录](maintenance/development-checks-2026-12-13.md)：从零选题、返修回复、投稿文件准备及运行文档清理；已纳入当前主版本，独立人工验收尚未完成。
  - [评测维护与人工校准](.agents/skills/empirical-paper-writing/evals/human-calibration/README.md)：评测使用固定历史版本，主分支更新不代表已完成独立评分或模型对照。
  - [评测索引及历史版本](.agents/skills/empirical-paper-writing/evals/README.md)
- [缝纫字母工坊](https://clairesmile12.github.io/12-/)
