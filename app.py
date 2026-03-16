"""
Mix Tools - 多功能 HTTP 服务
提供各种实用小工具
"""

from flask import Flask, request, jsonify
import base64
import datetime
import json
import re
from typing import Tuple

app = Flask(__name__)


def html_escape(text: str) -> str:
    """HTML 转义"""
    return (text
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&#39;'))


# HTML 模板 - 导航页
def render_nav_page() -> str:
    return '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mix Tools - 多功能工具箱</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container { max-width: 800px; margin: 0 auto; }
        h1 {
            text-align: center;
            color: white;
            margin-bottom: 30px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .tool-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }
        .tool-card {
            background: white;
            border-radius: 10px;
            padding: 20px;
            text-decoration: none;
            color: #333;
            transition: transform 0.2s, box-shadow 0.2s;
            text-align: center;
        }
        .tool-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 20px rgba(0,0,0,0.2);
        }
        .tool-card .icon { font-size: 2em; margin-bottom: 10px; }
        .tool-card .title { font-weight: bold; font-size: 1.1em; }
        .tool-card .desc { font-size: 0.85em; color: #666; margin-top: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Mix Tools</h1>
        <div class="tool-grid">
            <a href="/ip" class="tool-card">
                <div class="icon">&#127760;</div>
                <div class="title">获取 IP</div>
                <div class="desc">获取请求方的 IP 地址</div>
            </a>
            <a href="/base64" class="tool-card">
                <div class="icon">&#128221;</div>
                <div class="title">Base64</div>
                <div class="desc">Base64 编码与解码</div>
            </a>
            <a href="/hex" class="tool-card">
                <div class="icon">&#128290;</div>
                <div class="title">HEX</div>
                <div class="desc">HEX 编码与解码</div>
            </a>
            <a href="/timestamp" class="tool-card">
                <div class="icon">&#9201;</div>
                <div class="title">时间戳转换</div>
                <div class="desc">时间戳转日期时间</div>
            </a>
            <a href="/json" class="tool-card">
                <div class="icon">&#123;&#125;</div>
                <div class="title">JSON 格式化</div>
                <div class="desc">JSON 美化与校验</div>
            </a>
            <a href="/sql" class="tool-card">
                <div class="icon">&#128190;</div>
                <div class="title">SQL 格式化</div>
                <div class="desc">SQL 语句美化</div>
            </a>
            <a href="/wordcount" class="tool-card">
                <div class="icon">&#128202;</div>
                <div class="title">字数统计</div>
                <div class="desc">统计字符数、词数等</div>
            </a>
        </div>
    </div>
</body>
</html>'''


# 通用工具页面模板
def render_tool_page(title: str, content: str) -> str:
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html_escape(title)} - Mix Tools</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{ max-width: 800px; margin: 0 auto; }}
        .back-link {{
            display: inline-block;
            color: white;
            text-decoration: none;
            margin-bottom: 20px;
            opacity: 0.8;
        }}
        .back-link:hover {{ opacity: 1; }}
        h1 {{
            color: white;
            margin-bottom: 20px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }}
        .card {{
            background: white;
            border-radius: 10px;
            padding: 25px;
            margin-bottom: 20px;
        }}
        .form-group {{
            margin-bottom: 15px;
        }}
        label {{
            display: block;
            margin-bottom: 5px;
            font-weight: 500;
            color: #333;
        }}
        textarea {{
            width: 100%;
            min-height: 150px;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-family: 'Monaco', 'Consolas', monospace;
            font-size: 14px;
            resize: vertical;
        }}
        input[type="text"], input[type="number"] {{
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
        }}
        .btn-group {{
            display: flex;
            gap: 10px;
            margin-bottom: 15px;
        }}
        button {{
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            transition: background 0.2s;
        }}
        .btn-primary {{
            background: #667eea;
            color: white;
        }}
        .btn-primary:hover {{ background: #5a6fd6; }}
        .btn-secondary {{
            background: #6c757d;
            color: white;
        }}
        .btn-secondary:hover {{ background: #5a6268; }}
        .result {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            font-family: 'Monaco', 'Consolas', monospace;
            white-space: pre-wrap;
            word-break: break-all;
        }}
        .info {{ color: #666; font-size: 0.9em; margin-top: 10px; }}
        .ip-display {{
            font-size: 2em;
            text-align: center;
            padding: 30px;
            color: #667eea;
            font-weight: bold;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
        }}
        .stat-item {{
            text-align: center;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 5px;
        }}
        .stat-value {{
            font-size: 1.8em;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-label {{
            font-size: 0.9em;
            color: #666;
            margin-top: 5px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <a href="/" class="back-link">&larr; 返回首页</a>
        <h1>{html_escape(title)}</h1>
        {content}
    </div>
</body>
</html>'''


@app.route('/')
def index():
    """导航首页"""
    return render_nav_page()


@app.route('/ip')
def get_ip():
    """获取请求方 IP 地址"""
    ip = (request.headers.get('X-Forwarded-For', '').split(',')[0].strip() or
          request.headers.get('X-Real-IP', '') or
          request.headers.get('X-Client-IP', '') or
          request.remote_addr or 'Unknown')

    content = f'''
    <div class="card">
        <h2 style="margin-bottom: 20px;">您的 IP 地址</h2>
        <div class="ip-display">{html_escape(ip)}</div>
        <div class="info">
            <p>请求头信息：</p>
            <ul>
                <li>X-Forwarded-For: {html_escape(request.headers.get('X-Forwarded-For', '无'))}</li>
                <li>X-Real-IP: {html_escape(request.headers.get('X-Real-IP', '无'))}</li>
                <li>Remote Addr: {html_escape(request.remote_addr or '无')}</li>
            </ul>
        </div>
    </div>
    '''

    return render_tool_page('获取 IP', content)


@app.route('/base64', methods=['GET', 'POST'])
def base64_tool():
    """Base64 编码和解码"""
    result = ''
    input_text = ''

    if request.method == 'POST':
        input_text = request.form.get('input', '')
        action = request.form.get('action', 'encode')

        try:
            if action == 'encode':
                result = base64.b64encode(input_text.encode('utf-8')).decode('utf-8')
            else:
                result = base64.b64decode(input_text.encode('utf-8')).decode('utf-8')
        except Exception as e:
            result = f'错误: {str(e)}'

    result_html = f'<div class="form-group"><label>结果:</label><div class="result">{html_escape(result)}</div></div>' if result else ''

    content = f'''
    <div class="card">
        <form method="POST">
            <div class="form-group">
                <label>输入内容:</label>
                <textarea name="input" placeholder="请输入要编码或解码的内容">{html_escape(input_text)}</textarea>
            </div>
            <div class="btn-group">
                <button type="submit" name="action" value="encode" class="btn-primary">编码 (Encode)</button>
                <button type="submit" name="action" value="decode" class="btn-secondary">解码 (Decode)</button>
            </div>
        </form>
        {result_html}
    </div>
    '''

    return render_tool_page('Base64 编解码', content)


@app.route('/hex', methods=['GET', 'POST'])
def hex_tool():
    """HEX 编码和解码"""
    result = ''
    input_text = ''

    if request.method == 'POST':
        input_text = request.form.get('input', '')
        action = request.form.get('action', 'encode')

        try:
            if action == 'encode':
                result = input_text.encode('utf-8').hex()
            else:
                result = bytes.fromhex(input_text.strip()).decode('utf-8')
        except Exception as e:
            result = f'错误: {str(e)}'

    result_html = f'<div class="form-group"><label>结果:</label><div class="result">{html_escape(result)}</div></div>' if result else ''

    content = f'''
    <div class="card">
        <form method="POST">
            <div class="form-group">
                <label>输入内容:</label>
                <textarea name="input" placeholder="请输入要编码或解码的内容">{html_escape(input_text)}</textarea>
            </div>
            <div class="btn-group">
                <button type="submit" name="action" value="encode" class="btn-primary">编码 (Encode)</button>
                <button type="submit" name="action" value="decode" class="btn-secondary">解码 (Decode)</button>
            </div>
        </form>
        {result_html}
    </div>
    <div class="info">
        <p>说明：编码将字符串转换为十六进制表示，解码则相反。</p>
    </div>
    '''

    return render_tool_page('HEX 编解码', content)


def parse_timestamp(ts_str: str) -> Tuple[datetime.datetime, str]:
    """
    解析时间戳，自动判断是秒还是毫秒
    返回 datetime 对象和原始类型描述
    """
    ts_str = ts_str.strip()

    try:
        ts = float(ts_str)
    except ValueError:
        raise ValueError("无效的时间戳格式，请输入数字")

    if ts > 1e12:
        dt = datetime.datetime.fromtimestamp(ts / 1000, tz=datetime.timezone.utc)
        return dt, "毫秒"
    else:
        dt = datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc)
        return dt, "秒"


@app.route('/timestamp', methods=['GET', 'POST'])
def timestamp_tool():
    """时间戳转换"""
    result = ''
    input_ts = ''
    detected_type = ''

    if request.method == 'POST':
        input_ts = request.form.get('timestamp', '')

        try:
            dt, ts_type = parse_timestamp(input_ts)
            detected_type = ts_type
            result = dt.strftime('%Y-%m-%dT%H:%M:%S')
        except Exception as e:
            result = f'错误: {str(e)}'

    now_ts_sec = int(datetime.datetime.now().timestamp())
    now_ts_ms = now_ts_sec * 1000

    result_html = f'<div class="form-group"><label>结果 ({html_escape(detected_type)}):</label><div class="result">{html_escape(result)}</div></div>' if result else ''

    content = f'''
    <div class="card">
        <div class="info" style="margin-bottom: 20px;">
            <p>当前时间戳：<strong>{now_ts_sec}</strong> (秒) | <strong>{now_ts_ms}</strong> (毫秒)</p>
        </div>
        <form method="POST">
            <div class="form-group">
                <label>时间戳:</label>
                <input type="text" name="timestamp" value="{html_escape(input_ts)}" placeholder="请输入时间戳（秒或毫秒）">
            </div>
            <button type="submit" class="btn-primary">转换</button>
        </form>
        {result_html}
    </div>
    <div class="info">
        <p>说明：自动判断时间戳是秒还是毫秒，输出格式为 yyyy-MM-ddTHH:mm:ss</p>
        <p>判断规则：大于 10^12 的数值被视为毫秒时间戳</p>
    </div>
    '''

    return render_tool_page('时间戳转换', content)


@app.route('/json', methods=['GET', 'POST'])
def json_tool():
    """JSON 格式化"""
    result = ''
    input_json = ''
    error = ''

    if request.method == 'POST':
        input_json = request.form.get('json', '')

        try:
            parsed = json.loads(input_json)
            result = json.dumps(parsed, indent=2, ensure_ascii=False)
        except json.JSONDecodeError as e:
            error = f'JSON 解析错误: {str(e)}'
            result = input_json

    label_text = '错误' if error else '格式化结果'
    result_html = f'<div class="form-group"><label>{label_text}:</label><div class="result">{html_escape(result)}</div></div>' if result else ''
    error_html = f'<p style="color: red;">{html_escape(error)}</p>' if error else ''

    content = f'''
    <div class="card">
        <form method="POST">
            <div class="form-group">
                <label>输入 JSON:</label>
                <textarea name="json" placeholder="{{"key": "value"}}">{html_escape(input_json)}</textarea>
            </div>
            <button type="submit" class="btn-primary">格式化</button>
        </form>
        {result_html}
        {error_html}
    </div>
    <div class="info">
        <p>说明：输入 JSON 字符串，点击格式化按钮进行美化和校验。</p>
    </div>
    '''

    return render_tool_page('JSON 格式化', content)


@app.route('/sql', methods=['GET', 'POST'])
def sql_tool():
    """SQL 格式化"""
    result = ''
    input_sql = ''

    if request.method == 'POST':
        input_sql = request.form.get('sql', '')
        result = format_sql(input_sql)

    result_html = f'<div class="form-group"><label>格式化结果:</label><div class="result">{html_escape(result)}</div></div>' if result else ''

    content = f'''
    <div class="card">
        <form method="POST">
            <div class="form-group">
                <label>输入 SQL:</label>
                <textarea name="sql" placeholder="SELECT * FROM table WHERE id = 1">{html_escape(input_sql)}</textarea>
            </div>
            <button type="submit" class="btn-primary">格式化</button>
        </form>
        {result_html}
    </div>
    <div class="info">
        <p>说明：输入 SQL 语句，点击格式化按钮进行美化。</p>
    </div>
    '''

    return render_tool_page('SQL 格式化', content)


def format_sql(sql: str) -> str:
    """简单的 SQL 格式化"""
    keywords = [
        'SELECT', 'FROM', 'WHERE', 'AND', 'OR', 'ORDER BY', 'GROUP BY',
        'HAVING', 'LIMIT', 'OFFSET', 'JOIN', 'LEFT JOIN', 'RIGHT JOIN',
        'INNER JOIN', 'OUTER JOIN', 'ON', 'INSERT INTO', 'VALUES', 'UPDATE',
        'SET', 'DELETE FROM', 'CREATE TABLE', 'ALTER TABLE', 'DROP TABLE',
        'UNION', 'UNION ALL'
    ]

    formatted = sql.strip()

    for kw in keywords:
        pattern = r'\b' + kw + r'\b'
        formatted = re.sub(pattern, '\n' + kw, formatted, flags=re.IGNORECASE)

    formatted = re.sub(r'\n\s*\n', '\n', formatted)
    formatted = formatted.strip()

    lines = formatted.split('\n')
    indent_level = 0
    result_lines = []

    for line in lines:
        line = line.strip()
        if not line:
            continue

        decrease_keywords = ['AND', 'OR', 'WHERE', 'ORDER BY', 'GROUP BY', 'HAVING', 'LIMIT', 'OFFSET', 'ON']
        should_decrease = any(line.upper().startswith(kw) for kw in decrease_keywords)

        current_indent = indent_level
        if should_decrease and indent_level > 0:
            current_indent = indent_level - 1

        result_lines.append('    ' * current_indent + line)

        if '(' in line:
            indent_level += line.count('(')
        if ')' in line:
            indent_level -= line.count(')')
        indent_level = max(0, indent_level)

    return '\n'.join(result_lines)


@app.route('/wordcount', methods=['GET', 'POST'])
def wordcount_tool():
    """字数统计"""
    input_text = ''
    stats = None

    if request.method == 'POST':
        input_text = request.form.get('text', '')
        stats = count_text(input_text)

    stats_html = render_stats(stats) if stats else ''

    content = f'''
    <div class="card">
        <form method="POST">
            <div class="form-group">
                <label>输入文本:</label>
                <textarea name="text" placeholder="请输入要统计的文本">{html_escape(input_text)}</textarea>
            </div>
            <button type="submit" class="btn-primary">统计</button>
        </form>
        {stats_html}
    </div>
    '''

    return render_tool_page('字数统计', content)


def count_text(text: str) -> dict:
    """统计文本信息"""
    chars_no_space = len(text.replace(' ', '').replace('\n', '').replace('\t', '').replace('\r', ''))
    chars_with_space = len(text)
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    english_letters = len(re.findall(r'[a-zA-Z]', text))
    digits = len(re.findall(r'\d', text))
    words = len(re.findall(r'\b[a-zA-Z]+\b', text))
    chinese_words = chinese_chars
    total_words = words + chinese_words
    lines = len(text.split('\n')) if text else 0
    paragraphs = len([line for line in text.split('\n') if line.strip()]) if text else 0

    return {
        'chars_no_space': chars_no_space,
        'chars_with_space': chars_with_space,
        'chinese_chars': chinese_chars,
        'english_letters': english_letters,
        'digits': digits,
        'words': words,
        'chinese_words': chinese_words,
        'total_words': total_words,
        'lines': lines,
        'paragraphs': paragraphs
    }


def render_stats(stats: dict) -> str:
    """渲染统计结果"""
    return f'''
    <div class="stats-grid" style="margin-top: 20px;">
        <div class="stat-item">
            <div class="stat-value">{stats['chars_with_space']}</div>
            <div class="stat-label">总字符数</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{stats['chars_no_space']}</div>
            <div class="stat-label">字符数(不含空格)</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{stats['chinese_chars']}</div>
            <div class="stat-label">中文字符</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{stats['english_letters']}</div>
            <div class="stat-label">英文字母</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{stats['digits']}</div>
            <div class="stat-label">数字</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{stats['total_words']}</div>
            <div class="stat-label">总词数</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{stats['lines']}</div>
            <div class="stat-label">行数</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{stats['paragraphs']}</div>
            <div class="stat-label">段落数</div>
        </div>
    </div>
    '''


# ==================== API 接口 ====================

@app.route('/api/ip')
def api_get_ip():
    """API: 获取 IP"""
    ip = (request.headers.get('X-Forwarded-For', '').split(',')[0].strip() or
          request.headers.get('X-Real-IP', '') or
          request.headers.get('X-Client-IP', '') or
          request.remote_addr or 'Unknown')
    return jsonify({'ip': ip})


@app.route('/api/base64/encode', methods=['POST'])
def api_base64_encode():
    """API: Base64 编码"""
    data = request.get_json() or {}
    text = data.get('text', '')
    try:
        result = base64.b64encode(text.encode('utf-8')).decode('utf-8')
        return jsonify({'success': True, 'result': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/base64/decode', methods=['POST'])
def api_base64_decode():
    """API: Base64 解码"""
    data = request.get_json() or {}
    text = data.get('text', '')
    try:
        result = base64.b64decode(text.encode('utf-8')).decode('utf-8')
        return jsonify({'success': True, 'result': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/hex/encode', methods=['POST'])
def api_hex_encode():
    """API: HEX 编码"""
    data = request.get_json() or {}
    text = data.get('text', '')
    try:
        result = text.encode('utf-8').hex()
        return jsonify({'success': True, 'result': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/hex/decode', methods=['POST'])
def api_hex_decode():
    """API: HEX 解码"""
    data = request.get_json() or {}
    text = data.get('text', '')
    try:
        result = bytes.fromhex(text.strip()).decode('utf-8')
        return jsonify({'success': True, 'result': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/timestamp', methods=['POST'])
def api_timestamp():
    """API: 时间戳转换"""
    data = request.get_json() or {}
    ts_str = str(data.get('timestamp', ''))
    try:
        dt, ts_type = parse_timestamp(ts_str)
        return jsonify({
            'success': True,
            'result': dt.strftime('%Y-%m-%dT%H:%M:%S'),
            'type': ts_type
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/json/format', methods=['POST'])
def api_json_format():
    """API: JSON 格式化"""
    data = request.get_json() or {}
    json_str = data.get('json', '')
    try:
        parsed = json.loads(json_str)
        result = json.dumps(parsed, indent=2, ensure_ascii=False)
        return jsonify({'success': True, 'result': result})
    except json.JSONDecodeError as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/sql/format', methods=['POST'])
def api_sql_format():
    """API: SQL 格式化"""
    data = request.get_json() or {}
    sql = data.get('sql', '')
    try:
        result = format_sql(sql)
        return jsonify({'success': True, 'result': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/wordcount', methods=['POST'])
def api_wordcount():
    """API: 字数统计"""
    data = request.get_json() or {}
    text = data.get('text', '')
    try:
        stats = count_text(text)
        return jsonify({'success': True, 'result': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


if __name__ == '__main__':
    print("=" * 50)
    print("Mix Tools 服务启动中...")
    print("访问地址: http://127.0.0.1:5001")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5001, debug=True)