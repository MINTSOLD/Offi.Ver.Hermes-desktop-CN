#!/usr/bin/env python3
"""最终批次翻译 - 处理包含特殊字符的文本"""
from pathlib import Path

SRC_DIR = Path(r"C:\Users\Administrator\AppData\Local\hermes\hermes-agent\apps\desktop\src")

# 这些文本可能因为特殊字符（Unicode 引号 '）未匹配
TRANSLATIONS = [
    ("Couldn't check for updates", "无法检查更新"),
    ("You're all set", "已是最新版本"),
    ("Remote URL", "远程 URL"),
    ("Session token", "会话令牌"),
    ("LLM providers", "LLM 提供商"),
    ("Name required", "名称必填"),
    ("Give this MCP server a config key.", "为该 MCP 服务器提供一个配置键。"),
    ("MCP server saved", "MCP 服务器已保存"),
    ("Google Gemini", "Google Gemini"),
    ("xAI Grok", "xAI Grok"),
    ("Nous Portal", "Nous Portal"),
    ("Anthropic Claude", "Anthropic Claude"),
    ("OpenAI Codex / ChatGPT", "OpenAI Codex / ChatGPT"),
    ("Claude Code", "Claude Code"),
    ("Qwen Code", "Qwen Code"),
]


def translate_file(file_path):
    if not file_path.exists():
        return False
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return False

    original = content
    changes = 0

    for english, chinese in TRANSLATIONS:
        for quote in ['"', "'", "`"]:
            old = quote + english + quote
            new = quote + chinese + quote
            if old in content:
                count = content.count(old)
                content = content.replace(old, new)
                changes += count

        jsx_old = ">" + english + "<"
        jsx_new = ">" + chinese + "<"
        if jsx_old in content:
            count = content.count(jsx_old)
            content = content.replace(jsx_old, jsx_new)
            changes += count

        # 处理 ' 这类 Unicode 字符
        for fancy_quote in ["'", "'", "「", "」"]:
            old = fancy_quote + english + fancy_quote
            new = fancy_quote + chinese + fancy_quote
            if old in content:
                count = content.count(old)
                content = content.replace(old, new)
                changes += count

    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return changes
    return 0


files_to_translate = set()
for src_file in SRC_DIR.rglob('*.tsx'):
    if 'node_modules' in str(src_file) or '.test.' in str(src_file):
        continue
    files_to_translate.add(src_file)
for src_file in SRC_DIR.rglob('*.ts'):
    if 'node_modules' in str(src_file) or '.test.' in str(src_file):
        continue
    files_to_translate.add(src_file)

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
