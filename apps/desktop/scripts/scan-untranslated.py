#!/usr/bin/env python3
"""
扫描 Hermes Desktop 源码，查找所有硬编码的英文 UI 文本
输出一个待翻译文本清单
"""
import re
import json
import os
from pathlib import Path
from collections import defaultdict

SRC_DIR = Path(r"C:\Users\Administrator\AppData\Local\hermes\hermes-agent\apps\desktop\src")

# 匹配常见的UI文本模式
PATTERNS = [
    # JSX text content: >Some text<
    (re.compile(r'>\s*([A-Z][A-Za-z0-9 ,\.!?\'\-\(\)/&]{2,80})\s*<'), 'jsx_text'),
    # placeholder="text"
    (re.compile(r'placeholder\s*=\s*["\']([^"\']{2,80})["\']'), 'placeholder'),
    # title="text"
    (re.compile(r'\btitle\s*=\s*["\']([^"\']{2,80})["\']'), 'title'),
    # aria-label="text"
    (re.compile(r'aria-label\s*=\s*["\']([^"\']{2,80})["\']'), 'aria-label'),
    # alt="text"
    (re.compile(r'\balt\s*=\s*["\']([^"\']{2,80})["\']'), 'alt'),
    # label: 'text' or label: "text"
    (re.compile(r'\blabel\s*:\s*["\']([^"\']{2,80})["\']'), 'label'),
    # title: 'text' or title: "text" in objects
    (re.compile(r'\btitle\s*:\s*["\']([^"\']{2,80})["\']'), 'object_title'),
    # description: 'text'
    (re.compile(r'\bdescription\s*:\s*["\']([^"\']{2,80})["\']'), 'description'),
    # message: 'text'
    (re.compile(r'\bmessage\s*:\s*["\']([^"\']{2,80})["\']'), 'message'),
    # name: 'text'
    (re.compile(r'\bname\s*:\s*["\']([^"\']{2,80})["\']'), 'name'),
    # text: 'text'
    (re.compile(r'\btext\s*:\s*["\']([^"\']{2,80})["\']'), 'text'),
    # toast({title: 'text' or notify({title: 'text'
    (re.compile(r'title\s*:\s*["\']([^"\']{2,80})["\']'), 'notify_title'),
]

# 排除模式 - 跳过这些
EXCLUDE_PATTERNS = [
    re.compile(r'^https?://'),
    re.compile(r'^[a-z_]+$'),  # 纯小写标识符
    re.compile(r'^[A-Z_]+$'),  # 纯大写常量
    re.compile(r'^\$\{'),  # 模板字符串
    re.compile(r'^\d+$'),
    re.compile(r'^[a-z]+://'),
    re.compile(r'^\s*$'),
    re.compile(r'^[a-zA-Z0-9_-]+$'),  # 类名、ID等
    re.compile(r'^\.json$'),
    re.compile(r'^\.tsx?$'),
    re.compile(r'^\.css$'),
    re.compile(r'^\.html$'),
    re.compile(r'^/'),
    re.compile(r'^@'),
    re.compile(r'^[a-z][a-zA-Z0-9]*$'),  # 驼峰命名
    re.compile(r'^\s*[a-z]+\s*$'),  # 单个小写词
    re.compile(r'^true$|^false$|^null$|^undefined$'),
    re.compile(r'^\w+\.\w+'),  # 路径如 foo.bar
    re.compile(r'^[\{\}\[\]\(\)]'),  # 符号
    re.compile(r'^\d+(\.\d+)?(px|rem|em|%)?$'),  # CSS values
    re.compile(r'^(rgb|rgba|hsl|hsla)\('),  # 颜色
    re.compile(r'^[A-Z][a-z]+([A-Z][a-z]+)+$'),  # 驼峰命名
    re.compile(r'^__'),  # 内部标识符
    re.compile(r'^_'),
    re.compile(r'^(import|export|const|let|var|function|class|interface|type|enum) '),
    re.compile(r'^(if|else|for|while|switch|case|return|break|continue|throw|try|catch|finally) '),
    re.compile(r'^(new|this|super|self|null|undefined|true|false) '),
    re.compile(r'^(async|await|yield|static|public|private|protected|readonly) '),
    re.compile(r'^(get|set) '),
    re.compile(r'^(void|never|any|unknown) '),
    re.compile(r'^(string|number|boolean|object|symbol|bigint) '),
    re.compile(r'^(Array|Promise|Map|Set|Date|RegExp|Error) '),
    re.compile(r'^(Object|Function|Boolean|Number|String|Symbol) '),
    re.compile(r'^(JSON|Math|console|window|document|navigator|location|history) '),
    re.compile(r'^(React|Component|Fragment|Element|Node|Children) '),
    re.compile(r'^(useState|useEffect|useRef|useMemo|useCallback|useContext|useReducer) '),
    re.compile(r'^(useStore|useTranslation|useNavigate|useParams|useLocation|useRoute) '),
    re.compile(r'^(className|style|id|key|ref|onClick|onChange|onSubmit|onFocus|onBlur) '),
    re.compile(r'^(href|src|alt|title|placeholder|value|defaultValue|name|type|size|width|height) '),
    re.compile(r'^(color|background|backgroundColor|border|fontSize|fontWeight|fontFamily) '),
    re.compile(r'^(padding|margin|display|position|top|left|right|bottom|zIndex) '),
    re.compile(r'^(opacity|transform|transition|animation|flex|grid|gap) '),
    re.compile(r'^(min|max|step|minLength|maxLength|pattern|required|disabled|readOnly) '),
    re.compile(r'^(autoFocus|tabIndex|role|aria-label|aria-hidden|aria-expanded) '),
    re.compile(r'^(data-|aria-|x-)'),
    re.compile(r'^(on[A-Z])'),  # 事件处理器
    re.compile(r'^(is|has|can|should|will|did|was|were|are|been|being) '),
    re.compile(r'^(get|set) '),
]

# 排除的技术词汇
EXCLUDE_WORDS = {
    'codicon', 'Codicon', 'TODO', 'FIXME', 'NOTE', 'HACK', 'XXX',
    'cn', 'id', 'key', 'ref', 'null', 'undefined', 'true', 'false',
    'yes', 'no', 'ok', 'OK', 'cancel', 'Cancel', 'Yes', 'No',
    'on', 'off', 'auto', 'manual', 'default', 'custom',
    'info', 'warn', 'error', 'debug', 'trace', 'fatal',
    'api', 'url', 'uri', 'uuid', 'guid', 'id', 'pid', 'uid',
    'src', 'dst', 'src', 'dest', 'source', 'target', 'input', 'output',
    'left', 'right', 'top', 'bottom', 'center', 'middle', 'start', 'end',
    'min', 'max', 'avg', 'sum', 'count', 'total', 'index',
    'json', 'xml', 'html', 'css', 'js', 'ts', 'tsx', 'jsx',
    'png', 'jpg', 'jpeg', 'gif', 'svg', 'webp', 'ico', 'icns',
    'utf-8', 'utf8', 'ascii', 'utf-16', 'utf-32',
    'http', 'https', 'ws', 'wss', 'ftp', 'ssh', 'tcp', 'udp',
    'p2p', 'rpc', 'rest', 'graphql', 'grpc',
    'cpu', 'gpu', 'ram', 'rom', 'ssd', 'hdd', 'nvme', 'usb',
    'pc', 'mac', 'linux', 'windows', 'ios', 'android', 'web',
    'os', 'app', 'ui', 'ux', 'cli', 'gui', 'ide', 'sdk', 'api',
    'cmd', 'ctrl', 'alt', 'shift', 'tab', 'esc', 'enter', 'space',
    'backspace', 'delete', 'insert', 'home', 'end', 'pageup', 'pagedown',
    'arrowup', 'arrowdown', 'arrowleft', 'arrowright',
    'f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12',
    'rgb', 'rgba', 'hsl', 'hsla', 'hex', 'oklch', 'oklab',
    'px', 'em', 'rem', 'vh', 'vw', 'vmin', 'vmax', '%',
    'ms', 's', 'min', 'h', 'd', 'w', 'm', 'y',
    'kb', 'mb', 'gb', 'tb', 'pb',
    'b', 'kb', 'mb', 'gb', 'tb',
    'USD', 'CNY', 'EUR', 'JPY', 'GBP', 'RMB',
    'AM', 'PM', 'am', 'pm',
    'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun',
    'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday',
    'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec',
    'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December',
    'UTC', 'GMT', 'EST', 'PST', 'CST', 'EDT', 'PDT', 'CDT',
    'ISO', 'UTF', 'ASCII', 'MIME', 'URL', 'URI', 'URN',
    'REST', 'SOAP', 'XML', 'JSON', 'YAML', 'CSV', 'TSV',
    'PDF', 'DOC', 'DOCX', 'XLS', 'XLSX', 'PPT', 'PPTX',
    'ZIP', 'RAR', '7Z', 'TAR', 'GZ', 'BZ2',
    'MP3', 'MP4', 'WAV', 'FLAC', 'AAC', 'OGG', 'M4A', 'M4V',
    'JPEG', 'PNG', 'GIF', 'WEBP', 'SVG', 'ICO', 'BMP', 'TIFF',
    'HTML', 'CSS', 'SCSS', 'LESS', 'SASS',
    'JS', 'TS', 'JSX', 'TSX', 'MJS', 'CJS',
    'PY', 'RB', 'PHP', 'GO', 'RS', 'C', 'CPP', 'CS', 'JAVA', 'KT', 'SWIFT',
    'SH', 'BASH', 'ZSH', 'FISH', 'PS1', 'BAT', 'CMD',
    'SQL', 'NOSQL', 'MYSQL', 'POSTGRES', 'SQLITE', 'MONGODB', 'REDIS',
    'AWS', 'GCP', 'AZURE', 'ALIYUN', 'TENCENT', 'HUAWEI',
    'TODO', 'FIXME', 'NOTE', 'HACK', 'XXX', 'WARN',
    'SUCCESS', 'FAILURE', 'PENDING', 'RUNNING', 'STOPPED', 'PAUSED',
    'ENABLED', 'DISABLED', 'ACTIVE', 'INACTIVE', 'VISIBLE', 'HIDDEN',
    'PUBLIC', 'PRIVATE', 'PROTECTED', 'INTERNAL', 'EXTERNAL',
    'READ', 'WRITE', 'EXECUTE', 'DELETE', 'CREATE', 'UPDATE',
    'GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS',
    'OPEN', 'CLOSE', 'CONNECT', 'DISCONNECT', 'RECONNECT',
    'START', 'STOP', 'RESTART', 'PAUSE', 'RESUME', 'CANCEL',
    'TRUE', 'FALSE', 'YES', 'NO', 'ON', 'OFF', 'AUTO', 'MANUAL',
    'NEW', 'OLD', 'LATEST', 'EARLIEST', 'FIRST', 'LAST', 'NEXT', 'PREV',
    'PREVIOUS', 'CURRENT', 'NEXT', 'PREVIOUS', 'FIRST', 'LAST',
    'MIN', 'MAX', 'AVG', 'SUM', 'COUNT', 'TOTAL', 'INDEX',
    'ASC', 'DESC', 'UP', 'DOWN', 'LEFT', 'RIGHT',
    'TOP', 'BOTTOM', 'CENTER', 'MIDDLE', 'START', 'END',
    'WIDTH', 'HEIGHT', 'SIZE', 'COLOR', 'BACKGROUND', 'FOREGROUND',
    'BORDER', 'PADDING', 'MARGIN', 'GAP', 'FLEX', 'GRID',
    'ROW', 'COLUMN', 'CELL', 'TABLE', 'LIST', 'ITEM', 'ITEMS',
    'BUTTON', 'LINK', 'IMAGE', 'ICON', 'TEXT', 'LABEL', 'TITLE',
    'HEADER', 'FOOTER', 'SIDEBAR', 'MAIN', 'CONTENT', 'WRAPPER',
    'CONTAINER', 'BOX', 'CARD', 'PANEL', 'MODAL', 'DIALOG',
    'POPUP', 'TOOLTIP', 'MENU', 'DROPDOWN', 'SUBMENU',
    'TAB', 'TABS', 'ACCORDION', 'COLLAPSE', 'EXPAND',
    'FORM', 'INPUT', 'OUTPUT', 'SELECT', 'CHECKBOX', 'RADIO',
    'SLIDER', 'SWITCH', 'TOGGLE', 'BUTTON', 'BUTTONS',
    'CHART', 'GRAPH', 'PLOT', 'TABLE', 'GRID', 'LIST',
    'TREE', 'TIMELINE', 'CALENDAR', 'DATE', 'TIME', 'CLOCK',
    'AVATAR', 'BADGE', 'CHIP', 'TAG', 'LABEL', 'FLAG',
    'PROGRESS', 'LOADER', 'SPINNER', 'SKELETON', 'PLACEHOLDER',
    'ALERT', 'TOAST', 'NOTIFICATION', 'BANNER', 'CALLOUT',
    'MODAL', 'DRAWER', 'SHEET', 'POPOVER', 'DROPDOWN',
    'CAROUSEL', 'SLIDER', 'GALLERY', 'LIGHTBOX',
    'EDITOR', 'PREVIEW', 'DIFF', 'CODE', 'TERMINAL',
    'BREADCRUMB', 'PAGINATION', 'STEPPER', 'WIZARD',
    'EMPTY', 'LOADING', 'ERROR', 'SUCCESS', 'WARNING', 'INFO',
}

def should_exclude(text):
    """检查是否应该排除这个文本"""
    text = text.strip()

    if not text:
        return True

    # 太短或太长
    if len(text) < 2 or len(text) > 100:
        return True

    # 排除模式
    for pat in EXCLUDE_PATTERNS:
        if pat.match(text):
            return True

    # 排除词
    if text in EXCLUDE_WORDS:
        return True

    # 不包含任何英文字母
    if not re.search(r'[a-zA-Z]', text):
        return True

    # 全部是大写字母（可能是常量）
    if text.isupper() and len(text) < 20:
        return True

    # 全部是小写字母（可能是属性名）
    if text.islower() and ' ' not in text and '_' not in text and len(text) < 20:
        return True

    return False

def has_chinese(text):
    """检查文本是否包含中文字符"""
    return bool(re.search(r'[\u4e00-\u9fff]', text))

# 收集所有待翻译的文本
texts_by_key = defaultdict(set)  # key -> set of (file, line)
all_texts = []

for src_file in SRC_DIR.rglob('*.tsx'):
    if 'node_modules' in str(src_file) or '.test.' in str(src_file):
        continue

    try:
        with open(src_file, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading {src_file}: {e}")
        continue

    lines = content.split('\n')

    for line_num, line in enumerate(lines, 1):
        # 跳过包含中文的行（已经翻译过的）
        if has_chinese(line):
            continue

        # 跳过注释
        if line.strip().startswith('//') or line.strip().startswith('/*') or line.strip().startswith('*'):
            continue

        # 跳过 import 语句
        if 'import ' in line and ('from' in line or 'require' in line):
            continue

        # 跳过 type/interface 定义
        if line.strip().startswith('type ') or line.strip().startswith('interface '):
            continue

        for pattern, kind in PATTERNS:
            for match in pattern.finditer(line):
                text = match.group(1).strip()
                if not should_exclude(text):
                    key = (text, kind)
                    texts_by_key[key].add((str(src_file.relative_to(SRC_DIR)), line_num))
                    all_texts.append((text, kind, str(src_file.relative_to(SRC_DIR)), line_num))

# 输出统计
print(f"Total unique texts to translate: {len(texts_by_key)}")
print(f"Total occurrences: {len(all_texts)}")
print()
print("=" * 80)
print("Top 100 texts by occurrence count:")
print("=" * 80)

# 按出现次数排序
sorted_texts = sorted(texts_by_key.items(), key=lambda x: -len(x[1]))

for (text, kind), locations in sorted_texts[:100]:
    count = len(locations)
    print(f"[{count:3d}x] [{kind:15s}] {text[:80]}")
    if count <= 3:
        for loc in locations:
            print(f"        {loc[0]}:{loc[1]}")
