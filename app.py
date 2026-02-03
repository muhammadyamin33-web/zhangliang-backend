import os
import sys
from flask import Flask, send_from_directory, request, jsonify
from flask_cors import CORS

# --- 导入现有项目模块 ---
# 尝试从同级目录导入 models 和 routes
# 如果这些文件缺失，请确保从备份中恢复它们
try:
    from models import db
except ImportError:
    print("WARNING: Could not import 'db' from 'models'. Database features may not work.")
    db = None

try:
    from routes import bp
except ImportError:
    # 尝试其他常见的命名
    try:
        from routes import api as bp
    except ImportError:
        try:
            from routes import main as bp
        except ImportError:
            print("WARNING: Could not import Blueprint from 'routes'. API endpoints may be missing.")
            bp = None

# --- 路径处理辅助函数 ---

def get_base_path():
    """获取程序运行的基础路径（EXE所在目录 或 脚本所在目录）"""
    if getattr(sys, 'frozen', False):
        # 如果是打包后的 exe，使用 exe 所在目录
        return os.path.dirname(sys.executable)
    # 开发模式下使用当前文件目录
    return os.path.dirname(os.path.abspath(__file__))

def get_resource_path(relative_path):
    """获取静态资源路径（兼容 PyInstaller 临时目录）"""
    if getattr(sys, 'frozen', False):
        # PyInstaller 解压路径
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

# --- Flask 应用初始化 ---

# 设置 static_folder 指向资源目录
static_folder = get_resource_path('static')
app = Flask(__name__, static_folder=static_folder, static_url_path='')

# 启用 CORS
CORS(app)

# --- 配置 ---

BASE_DIR = get_base_path()

# 1. 数据库路径：放在 EXE 同级目录
DB_PATH = os.path.join(BASE_DIR, 'zhangliang.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 2. 上传文件路径：放在 EXE 同级目录
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
if not os.path.exists(UPLOAD_FOLDER):
    try:
        os.makedirs(UPLOAD_FOLDER)
        print(f"Created upload directory: {UPLOAD_FOLDER}")
    except Exception as e:
        print(f"Error creating upload directory: {e}")

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 3. 其他配置
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB limit

# --- 初始化扩展 ---
if db:
    db.init_app(app)

# --- 注册路由 ---
if bp:
    app.register_blueprint(bp)

# --- 静态文件服务 ---

@app.route('/')
def index():
    """服务 React 前端入口"""
    if os.path.exists(os.path.join(app.static_folder, 'index.html')):
        return app.send_static_file('index.html')
    return "Error: index.html not found in static folder. Please build frontend first.", 404

@app.route('/<path:path>')
def serve_static(path):
    """服务静态文件，支持 React Router"""
    # 1. 尝试直接返回文件
    file_path = os.path.join(app.static_folder, path)
    if os.path.exists(file_path):
        return send_from_directory(app.static_folder, path)
    
    # 2. 如果是 API 请求但没匹配到路由，返回 404
    if path.startswith('api/'):
        return jsonify({"error": "API endpoint not found"}), 404
        
    # 3. 否则返回 index.html (前端路由)
    if os.path.exists(os.path.join(app.static_folder, 'index.html')):
        return app.send_static_file('index.html')
    
    return "Not Found", 404

# --- 启动入口 ---

def init_db():
    """初始化数据库"""
    if db:
        with app.app_context():
            # 确保表存在
            db.create_all()
            print(f"Database initialized at {DB_PATH}")

if __name__ == '__main__':
    # 初始化数据库
    init_db()
    
    # 启动应用
    print(f"Starting server on http://127.0.0.1:5000")
    print(f"Static folder: {static_folder}")
    print(f"Upload folder: {UPLOAD_FOLDER}")
    
    app.run(host='127.0.0.1', port=5000, debug=True)
