#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的HTTP服务器，用于接收截图文件
支持文件上传和基本的文件管理功能
"""

from flask import Flask, request, jsonify, render_template_string, send_from_directory
import os
import json
from datetime import datetime
from werkzeug.utils import secure_filename
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# 配置
UPLOAD_FOLDER = 'received_screenshots'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# 创建上传目录
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
    logger.info(f"创建上传目录: {UPLOAD_FOLDER}")

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# HTML模板
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>截图服务器</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            text-align: center;
            margin-bottom: 30px;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }
        .stat-number {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }
        .upload-section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }
        .file-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 30px;
        }
        .file-card {
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }
        .file-card:hover {
            transform: translateY(-5px);
        }
        .file-image {
            width: 100%;
            height: 200px;
            object-fit: cover;
        }
        .file-info {
            padding: 15px;
        }
        .file-name {
            font-weight: bold;
            margin-bottom: 5px;
            word-break: break-all;
        }
        .file-meta {
            color: #666;
            font-size: 0.9em;
        }
        .upload-form {
            border: 2px dashed #ddd;
            border-radius: 10px;
            padding: 40px;
            text-align: center;
            transition: border-color 0.3s;
        }
        .upload-form:hover {
            border-color: #667eea;
        }
        .btn {
            background: #667eea;
            color: white;
            padding: 12px 24px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            transition: background 0.3s;
        }
        .btn:hover {
            background: #5a6fd8;
        }
        .refresh-btn {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: #28a745;
            color: white;
            border: none;
            border-radius: 50px;
            padding: 15px 20px;
            cursor: pointer;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>📸 截图服务器</h1>
        <p>接收和管理屏幕截图文件</p>
    </div>

    <div class="stats">
        <div class="stat-card">
            <div class="stat-number">{{ file_count }}</div>
            <div>总文件数</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">{{ total_size }}</div>
            <div>总大小</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">{{ server_status }}</div>
            <div>服务状态</div>
        </div>
    </div>

    <div class="upload-section">
        <h2>📤 上传文件</h2>
        <form class="upload-form" action="/upload" method="post" enctype="multipart/form-data">
            <div>
                <input type="file" name="image" accept="image/*" required>
                <br><br>
                <button type="submit" class="btn">上传图片</button>
            </div>
        </form>
    </div>

    <div class="file-grid">
        {% for file in files %}
        <div class="file-card">
            <img src="/files/{{ file.name }}" alt="{{ file.name }}" class="file-image" 
                 onerror="this.src='data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjZGRkIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCIgZm9udC1zaXplPSIxNCIgZmlsbD0iIzk5OSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPuaXoOazleaYvuekujwvdGV4dD48L3N2Zz4='">
            <div class="file-info">
                <div class="file-name">{{ file.name }}</div>
                <div class="file-meta">
                    大小: {{ file.size }}<br>
                    时间: {{ file.time }}
                </div>
            </div>
        </div>
        {% endfor %}
    </div>

    <button class="refresh-btn" onclick="location.reload()">🔄 刷新</button>

    <script>
        // 自动刷新页面
        setTimeout(() => location.reload(), 30000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """主页 - 显示文件列表和统计信息"""
    try:
        files = []
        total_size = 0
        
        if os.path.exists(UPLOAD_FOLDER):
            for filename in os.listdir(UPLOAD_FOLDER):
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                if os.path.isfile(filepath) and allowed_file(filename):
                    stat = os.stat(filepath)
                    size = stat.st_size
                    total_size += size
                    
                    # 格式化文件大小
                    if size < 1024:
                        size_str = f"{size} B"
                    elif size < 1024 * 1024:
                        size_str = f"{size / 1024:.1f} KB"
                    else:
                        size_str = f"{size / (1024 * 1024):.1f} MB"
                    
                    # 格式化时间
                    time_str = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                    
                    files.append({
                        'name': filename,
                        'size': size_str,
                        'time': time_str
                    })
        
        # 按时间排序（最新的在前）
        files.sort(key=lambda x: x['time'], reverse=True)
        
        # 格式化总大小
        if total_size < 1024:
            total_size_str = f"{total_size} B"
        elif total_size < 1024 * 1024:
            total_size_str = f"{total_size / 1024:.1f} KB"
        else:
            total_size_str = f"{total_size / (1024 * 1024):.1f} MB"
        
        return render_template_string(HTML_TEMPLATE, 
                                    files=files,
                                    file_count=len(files),
                                    total_size=total_size_str,
                                    server_status="运行中")
    
    except Exception as e:
        logger.error(f"显示主页时出错: {str(e)}")
        return f"服务器错误: {str(e)}", 500

@app.route('/upload', methods=['POST'])
def upload_file():
    """处理文件上传"""
    try:
        # 检查是否有文件
        if 'image' not in request.files:
            return jsonify({'error': '没有选择文件'}), 400
        
        file = request.files['image']
        
        # 检查文件名
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        if file and allowed_file(file.filename):
            # 安全的文件名
            filename = secure_filename(file.filename)
            
            # 如果文件已存在，添加时间戳
            if os.path.exists(os.path.join(app.config['UPLOAD_FOLDER'], filename)):
                name, ext = os.path.splitext(filename)
                timestamp = datetime.now().strftime("_%Y%m%d_%H%M%S")
                filename = f"{name}{timestamp}{ext}"
            
            # 保存文件
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # 获取额外信息
            timestamp = request.form.get('timestamp', datetime.now().isoformat())
            original_filename = request.form.get('filename', filename)
            
            # 记录日志
            logger.info(f"文件上传成功: {filename} (原名: {original_filename})")
            logger.info(f"时间戳: {timestamp}")
            
            # 返回成功响应
            response_data = {
                'message': '文件上传成功',
                'filename': filename,
                'original_filename': original_filename,
                'timestamp': timestamp,
                'size': os.path.getsize(filepath)
            }
            
            return jsonify(response_data), 200
        
        else:
            return jsonify({'error': '不支持的文件类型'}), 400
    
    except Exception as e:
        logger.error(f"文件上传失败: {str(e)}")
        return jsonify({'error': f'上传失败: {str(e)}'}), 500

@app.route('/files/<filename>')
def uploaded_file(filename):
    """提供文件访问"""
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    except Exception as e:
        logger.error(f"文件访问失败: {str(e)}")
        return "文件不存在", 404

@app.route('/api/status')
def api_status():
    """API状态接口"""
    try:
        file_count = 0
        total_size = 0
        
        if os.path.exists(UPLOAD_FOLDER):
            for filename in os.listdir(UPLOAD_FOLDER):
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                if os.path.isfile(filepath) and allowed_file(filename):
                    file_count += 1
                    total_size += os.path.getsize(filepath)
        
        return jsonify({
            'status': 'running',
            'file_count': file_count,
            'total_size': total_size,
            'upload_folder': UPLOAD_FOLDER,
            'max_file_size': MAX_CONTENT_LENGTH,
            'allowed_extensions': list(ALLOWED_EXTENSIONS)
        })
    
    except Exception as e:
        logger.error(f"获取状态失败: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/files')
def api_files():
    """获取文件列表API"""
    try:
        files = []
        
        if os.path.exists(UPLOAD_FOLDER):
            for filename in os.listdir(UPLOAD_FOLDER):
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                if os.path.isfile(filepath) and allowed_file(filename):
                    stat = os.stat(filepath)
                    files.append({
                        'name': filename,
                        'size': stat.st_size,
                        'modified': stat.st_mtime,
                        'url': f'/files/{filename}'
                    })
        
        # 按修改时间排序
        files.sort(key=lambda x: x['modified'], reverse=True)
        
        return jsonify({'files': files})
    
    except Exception as e:
        logger.error(f"获取文件列表失败: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 截图服务器启动中...")
    print(f"📁 上传目录: {UPLOAD_FOLDER}")
    print(f"📏 最大文件大小: {MAX_CONTENT_LENGTH / (1024*1024):.1f} MB")
    print(f"📋 支持的文件类型: {', '.join(ALLOWED_EXTENSIONS)}")
    print("=" * 60)
    print("🌐 访问地址:")
    print("   主页: http://localhost:8080")
    print("   上传API: http://localhost:8080/upload")
    print("   状态API: http://localhost:8080/api/status")
    print("=" * 60)
    
    try:
        app.run(host='0.0.0.0', port=8080, debug=False)
    except KeyboardInterrupt:
        print("\n服务器已停止")
    except Exception as e:
        print(f"服务器启动失败: {e}")
