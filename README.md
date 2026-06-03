# Hermes Agent 中文版

🇨🇳 **Hermes Agent 的完整中文本地化版本** - 让中国用户能够直接使用，无需英文基础。

## 简介

这是 [Hermes Agent](https://github.com/NousResearch/hermes-agent) 的中文本地化版本。我们对整个桌面应用（Hermes Desktop）的所有用户界面文本进行了完整汉化，包括：

- ✅ 主界面（侧边栏、聊天窗口、工具栏）
- ✅ 设置页面（所有配置项的标签和描述）
- ✅ 命令中心、定时任务、智能体、配置文件
- ✅ 消息平台（Telegram、Discord、Slack、Matrix、Signal、WhatsApp）
- ✅ MCP 服务器管理、模型选择、技能管理
- ✅ 文件树、终端、预览面板
- ✅ 安装向导、引导流程、错误提示
- ✅ 通知、对话框、菜单、工具提示

## 特性

- **完整汉化**：所有用户可见的英文文本均已翻译为中文
- **保留品牌名称**：Nous Portal、Anthropic Claude、xAI Grok 等产品/品牌名称保持英文
- **代码兼容**：使用 i18n 国际化框架实现，易于维护和扩展
- **持续更新**：支持从上游拉取最新功能而不丢失汉化
- **开箱即用**：下载后即可直接使用，无需额外配置

## 截图

[此处可放置汉化后的截图]

## 安装

### Windows

1. 从 [Releases](https://github.com/MINTSOLD/hermes-agent-cn/releases) 页面下载最新版本的 `Hermes-Setup-*.exe`
2. 双击安装包进行安装
3. 启动 Hermes Desktop 即可使用

### 从源码构建

```bash
# 克隆仓库
git clone https://github.com/MINTSOLD/hermes-agent-cn.git
cd hermes-agent-cn/apps/desktop

# 安装依赖
npm install

# 开发模式
npm run dev

# 构建生产版本
npm run dist:win
```

## 汉化方法

我们采用 **i18n 国际化方案**：

1. 使用 `i18next` + `react-i18next` 框架
2. 所有翻译文本集中在 `src/i18n/locales/zh-CN.json`
3. 代码中通过 `t('key')` 函数调用翻译
4. 便于后续从上游更新时不会丢失汉化

## 更新策略

为了保护汉化成果不被上游更新覆盖，我们采用以下策略：

1. **关注分支**：在 GitHub 上 Watch 本仓库，第一时间获取合并通知
2. **手动合并**：定期从上游 `NousResearch/hermes-agent` 拉取更新
3. **冲突解决**：使用 Git 三方合并，仅在源码冲突时手动解决
4. **版本标记**：本仓库使用 `-cn` 后缀标识汉化版本

### 从上游同步

```bash
# 添加上游远程
git remote add upstream https://github.com/NousResearch/hermes-agent.git

# 拉取上游更新
git fetch upstream

# 合并上游 main 分支
git merge upstream/main

# 解决可能的冲突
# 检查新增的英文 UI 文本，添加到 src/i18n/locales/zh-CN.json
```

## 项目结构

```
hermes-agent-cn/
├── apps/
│   └── desktop/          # Hermes Desktop 桌面客户端
│       ├── src/
│       │   ├── i18n/     # 国际化配置和语言包
│       │   │   ├── index.ts
│       │   │   └── locales/
│       │   │       └── zh-CN.json    # 中文翻译
│       │   ├── app/      # 应用路由和页面
│       │   ├── components/  # 通用组件
│       │   ├── lib/      # 工具库
│       │   ├── store/    # 状态管理
│       │   └── ...
│       └── package.json
├── agent/                # Agent 核心
├── hermes_cli/           # 命令行工具
├── gateway/              # 消息网关
└── ...
```

## 贡献

欢迎贡献新的翻译或改进现有翻译！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/improve-translation`)
3. 提交更改 (`git commit -am '改进 XX 翻译'`)
4. 推送到分支 (`git push origin feature/improve-translation`)
5. 创建 Pull Request

## 许可

本项目基于原 Hermes Agent 项目，遵循相同的 MIT 许可证。

## 致谢

- [Nous Research](https://nousresearch.com/) - 原始 Hermes Agent 项目
- 所有贡献者

## 相关链接

- 原项目: https://github.com/NousResearch/hermes-agent
- 文档: https://hermes-agent.nousresearch.com/docs
- 问题反馈: https://github.com/MINTSOLD/hermes-agent-cn/issues
