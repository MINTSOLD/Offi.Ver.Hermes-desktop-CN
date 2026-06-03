# 更新日志

所有显著的更改都会记录在此文件中。

## [0.15.1-cn.1] - 2026-06-03

### 新增
- 完整中文本地化（Hermes Desktop 桌面客户端）
- i18next 国际化框架集成
- 中文语言包 (`src/i18n/locales/zh-CN.json`)

### 翻译覆盖范围
- 主界面：侧边栏、聊天窗口、工具栏
- 设置页面：所有配置项的标签和描述
- 命令中心、定时任务、智能体、配置文件
- 消息平台：Telegram、Discord、Slack、Matrix、Signal、WhatsApp
- MCP 服务器管理、模型选择、技能管理
- 文件树、终端、预览面板
- 安装向导、引导流程、错误提示
- 通知、对话框、菜单、工具提示

### 保留（不翻译）
- 产品/品牌名称：Nous Portal、Anthropic Claude、xAI Grok、Google Gemini、OpenAI Codex、Claude Code、Qwen Code
- 编程语言、框架名
- URL、邮箱等
- 代码中的英文标识符

### 技术变更
- 新增依赖：`i18next`, `react-i18next`, `i18next-browser-languagedetector`
- 修改 `main.tsx` 引入 i18n 初始化
- 修改所有 UI 组件使用翻译函数或直接使用中文
