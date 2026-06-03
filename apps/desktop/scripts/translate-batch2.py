#!/usr/bin/env python3
"""
批量翻译 Hermes Desktop 源码中剩余的英文 UI 文本 - 修复版
"""
import re
from pathlib import Path

SRC_DIR = Path(r"C:\Users\Administrator\AppData\Local\hermes\hermes-agent\apps\desktop\src")

# 翻译映射: (English, Chinese)
TRANSLATIONS = [
    # Updates overlay
    ("Looking for updates…", "正在检查更新…"),
    ("Update not available", "没有可用更新"),
    ("You're all set", "已是最新版本"),
    ("New update available", "有可用更新"),
    ("Update from your terminal", "从终端更新"),
    ("Hermes will close to apply the update.", "Hermes 将关闭以应用更新。"),
    ("Couldn't check for updates", "无法检查更新"),

    # Agents
    ("Spawn tree", "生成树"),
    ("Live subagent activity for the current turn.", "当前回合的实时子智能体活动。"),
    ("No live subagents", "无活跃子智能体"),

    # Artifacts
    ("No artifacts found", "未找到工件"),

    # Chat
    ("Add context", "添加上下文"),

    # Composer
    ("Prompt snippets", "提示片段"),
    ("Pick a starter prompt to drop into the composer.", "选择一个起始提示放入输入框。"),
    ("Common commands", "常用命令"),
    ("Edit queued turn", "编辑排队的回合"),
    ("Send queued turn now", "立即发送排队的回合"),
    ("Delete queued turn", "删除排队的回合"),
    ("Desktop theme suggestions", "桌面主题建议"),
    ("No matching themes.", "没有匹配的主题。"),
    ("Attach a URL", "附加 URL"),
    ("Hermes will fetch the page and include it as context for this turn.", "Hermes 将获取该页面并将其作为本回合的上下文。"),

    # Preview
    ("Send this entry to chat", "将此条目发送到聊天"),
    ("Sent to chat", "已发送到聊天"),
    ("Resize preview console", "调整预览控制台大小"),
    ("Clear console", "清空控制台"),
    ("No console messages yet.", "暂无控制台消息。"),
    ("Click to select · shift-click to extend · drag to composer", "单击选择 · shift+单击扩展 · 拖动到输入框"),
    ("Preview unavailable", "预览不可用"),
    ("Preview anyway", "仍要预览"),
    ("No inline preview", "无内联预览"),
    ("Try again", "重试"),
    ("Restarting preview server", "正在重启预览服务器"),
    ("Preview server restarted", "预览服务器已重启"),
    ("Preview restart failed", "预览重启失败"),
    ("Workspace changed, reloading preview", "工作区已更改，正在重新加载预览"),
    ("Close preview pane", "关闭预览面板"),

    # Sidebar
    ("Copy ID", "复制 ID"),
    ("Rename session", "重命名会话"),
    ("Give this chat a memorable title. Leave empty to clear.", "为这个聊天起一个易记的标题。留空以清除。"),
    ("Untitled session", "未命名会话"),
    ("Session actions", "会话操作"),

    # Command center
    ("Search sessions, views, and actions", "搜索会话、视图和操作"),
    ("No sessions yet.", "暂无会话。"),
    ("Loading status...", "加载状态中..."),
    ("Recent logs", "最近日志"),
    ("Loading usage...", "加载使用情况..."),
    ("Daily tokens", "每日令牌"),
    ("No daily activity.", "暂无每日活动。"),
    ("No model usage yet.", "暂无模型使用情况。"),
    ("No skill activity yet.", "暂无技能活动。"),

    # Cron
    ("This desktop", "此桌面"),
    ("Every 15 minutes", "每 15 分钟"),
    ("Cron triggered", "定时任务已触发"),
    ("Cron deleted", "定时任务已删除"),
    ("Cron created", "定时任务已创建"),
    ("Cron updated", "定时任务已更新"),
    ("Delete cron job?", "删除定时任务？"),
    ("Trigger now", "立即触发"),

    # Settings - Keys
    ("Bot token", "机器人令牌"),
    ("Open provider docs", "打开提供商文档"),
    ("Clear value", "清除值"),
    ("Credential saved", "凭据已保存"),
    ("Credential removed", "凭据已移除"),
    ("Remote gateway incomplete", "远程网关配置不完整"),
    ("Not set", "未设置"),
    ("Search models", "搜索模型"),

    # Model picker
    ("Edit message", "编辑消息"),
    ("Export session", "导出会话"),
    ("Delete session", "删除会话"),
    ("Unsaved changes", "未保存的更改"),
]


def translate_file(file_path):
    """翻译单个文件中的英文文本"""
    if not file_path.exists():
        return False

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return False

    original = content
    changes = 0

    for english, chinese in TRANSLATIONS:
        # 替换所有可能的引号形式
        # 使用简单的字符串替换而不是正则

        # 双引号
        dq_old = '"' + english + '"'
        dq_new = '"' + chinese + '"'
        if dq_old in content:
            count = content.count(dq_old)
            content = content.replace(dq_old, dq_new)
            changes += count

        # 单引号
        sq_old = "'" + english + "'"
        sq_new = "'" + chinese + "'"
        if sq_old in content:
            count = content.count(sq_old)
            content = content.replace(sq_old, sq_new)
            changes += count

        # 反引号
        bq_old = "`" + english + "`"
        bq_new = "`" + chinese + "`"
        if bq_old in content:
            count = content.count(bq_old)
            content = content.replace(bq_old, bq_new)
            changes += count

        # JSX text: >English<
        jsx_old = ">" + english + "<"
        jsx_new = ">" + chinese + "<"
        if jsx_old in content:
            count = content.count(jsx_old)
            content = content.replace(jsx_old, jsx_new)
            changes += count

    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return changes
    return 0


# 收集所有需要翻译的文件
files_to_translate = set()

# 扫描所有源文件
for src_file in SRC_DIR.rglob('*.tsx'):
    if 'node_modules' in str(src_file) or '.test.' in str(src_file):
        continue
    files_to_translate.add(src_file)

for src_file in SRC_DIR.rglob('*.ts'):
    if 'node_modules' in str(src_file) or '.test.' in str(src_file):
        continue
    files_to_translate.add(src_file)

# 翻译所有文件
total_changes = 0
files_changed = 0
for file_path in sorted(files_to_translate):
    changes = translate_file(file_path)
    if changes > 0:
        files_changed += 1
        total_changes += changes
        print(f"  [{changes:3d} changes] {file_path.relative_to(SRC_DIR)}")

print()
print(f"Total: {total_changes} changes in {files_changed} files")
