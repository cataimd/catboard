# Catboard

Catboard 是基于 **Mochi IME** 改编的拓展版输入法，在原版基础上增加了语音与 AI 相关功能。它不是 Mochi IME 官方发布版。

原项目（作者 feice11 的 Mochi Compose 组件库）：https://github.com/feice11/mochi-compose

> 说明：Mochi IME 本体未开源，本仓库只开源 Catboard 新增/修改的部分（补丁脚本与新增代码），不包含原版代码与资源。构建需要你自己合法取得的原版 APK。

## 新增功能

- 离线语音识别新增 X-ASR 中英真流式模型（480ms，带标点，点击下载，国内源）
- 云端语音识别服务商扩展：硅基流动（国内/国际）、Groq、OpenAI、Together、Mistral Voxtral、DeepInfra、302.AI、OpenRouter、DeepSeek ASR、自定义 OpenAI 兼容接口
- DeepSeek ASR 支持（`/v1/tools/asr`）
- AI 自动整理听写：说完话后自动纠正识别错字、去口头语、整理通顺（需自备大模型 API key）
- 邮箱联想与记忆：输入 `@` 推荐域名，记住常用邮箱前缀
- 独立包名 `com.cataimd.catboard`，可与原版同时安装
- 新图标：纯白底三横线加圆点

## 仓库内容

- `src/em.java`：新增的邮箱联想 / AI 处理辅助代码
- `tools/`：对反编译 smali 的补丁脚本
- `site/`：个人项目站静态页

## 致谢

感谢 Mochi IME 作者 feice11。第三方词库与模型遵循各自许可证（见应用内关于页）。
