# 申论合集（每日更新）

每天北京时间 8:07 启动采集。每期记录官方原文链接、发布日期、好词、短句和按主题编写的示范段。自动任务通过关键词选材和分类。官方来源暂无可核实的新素材时，会在当期注明。

[按大主题查看网页合集](https://clairesmile12.github.io/12-/shenlun/)

来源包括《人民日报》数字报、《半月谈》官网、中国政府网、农业农村部官网、新华网、央视网、光明网、中国经济网、浙江在线和四川在线。句子须有具体动作和对象或可核对细节，纯表态、抒情和缺少证据的内容舍弃。优先选择近期较少出现的主题，文章、佳句和已写论证段按历史归档去重。

已核对的案例会标出事实、分论点、论据边界及卷别用法。自拟练习附自查要点和易失分处。

## 微信公众号同步

公众号工作流在每日定时归档成功后读取当日 Markdown。稿件保留仓库中的素材与来源，表格在手机端按条展开。有素材的日期才会生成图文。

### 每日预览与手动发布

默认用 GitHub 托管 runner 生成 HTML 预览。打开 **Actions → 每日申论同步到微信公众号**，在当期运行的 **Artifacts** 下载 `shenlun-wechat-preview`。解压后在浏览器打开 HTML，复制图文到公众号编辑器，选好封面后发布。可用工作流的 `preview` 模式重新生成指定日期的图文。

### 微信接口同步

如需通过微信接口直接同步，按以下步骤配置。

1. 在公众号后台确认草稿箱权限。准备公众号的 AppID、AppSecret，以及同一公众号中一张已上传为永久图片素材的封面 `media_id`。
2. 在仓库 **Settings → Secrets and variables → Actions → Secrets** 创建 `WECHAT_APP_ID`、`WECHAT_APP_SECRET`、`WECHAT_THUMB_MEDIA_ID`。把执行同步的 runner 的固定公网出口 IP 加入公众号 API IP 白名单。如使用带固定出口的 Linux runner，在 **Variables** 中把 `WECHAT_RUNNER` 设为它的专用标签，runner 需要能运行 `python3 -m pip`。
3. 在 **Actions → 每日申论同步到微信公众号** 以 `preview` 生成可下载的 HTML 预览，或以 `draft` 发送指定日期做草稿联调。可用北京时间的历史归档日期，例如 `2026-12-09`。预览使用 GitHub 托管 runner。
4. 草稿验证通过后，在 **Variables** 中把 `WECHAT_MODE` 设为 `draft`，每日同步到草稿箱。如果公众号已开通发布接口，可改成 `publish`，从下一期开始申请公开发布并查询结果。公开发布会生成文章链接。粉丝群发由公众号运营者在后台操作。留空或删除 `WECHAT_MODE` 可恢复每日预览。

同步会按当期标题查找已有草稿，保留后台已编辑的版本。自动发布还会先检查已发布记录。如果草稿已存在，或发布请求超时、仍在处理中，请先在微信后台确认对应日期的草稿及发布状态。已发布或已手动群发的日期无需再次手动同步。

[GitHub runner 出口 IP 说明](https://docs.github.com/en/actions/reference/runners/github-hosted-runners#ip-addresses)

## iPhone 每日锁屏

每天的网页部署会从最新一份有素材的归档生成竖版锁屏。打开 [每日锁屏数据](https://clairesmile12.github.io/12-/shenlun/wallpaper/latest.json) 可以找到图片地址和当期全文。

iPhone 快捷指令可获取上面的 JSON，读取 `date` 和 `image`。只有 `date` 等于用 `yyyy-MM-dd` 格式化的当天日期时，才下载 `image` 并用「设定墙纸照片」应用到锁定屏幕。每天设一个晚于归档时间的定时自动化，并选择「立即运行」。如当天未生成新图，保留已有锁屏。

## 每日归档

- [2026-12-09](daily/2026-12-09.md)
- [2026-12-08](daily/2026-12-08.md)
