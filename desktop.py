import os
import sys
import threading
import tkinter as tk
from tkinter import simpledialog, messagebox
import webview
import time

# Add the current directory to sys.path to ensure we can import app
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from app import app

def get_api_key():
    # Check for api_key.txt in the same directory as the executable or script
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        
    api_key_file = os.path.join(base_dir, 'api_key.txt')
    
    if os.path.exists(api_key_file):
        try:
            with open(api_key_file, 'r', encoding='utf-8') as f:
                key = f.read().strip()
                if key:
                    return key
        except Exception as e:
            print(f"Error reading API key: {e}")
    
    # Create a hidden root window for tkinter
    root = tk.Tk()
    root.withdraw()
    
    # Bring dialog to front
    root.attributes('-topmost', True)
    
    api_key = simpledialog.askstring("API Key Required", "请输入阿里千问API Key：\n(首次运行需要)", parent=root)
    
    if api_key:
        try:
            with open(api_key_file, 'w', encoding='utf-8') as f:
                f.write(api_key)
        except Exception as e:
            messagebox.showerror("错误", f"无法保存API Key: {e}")
            root.destroy()
            sys.exit(1)
            
        root.destroy()
        return api_key
    else:
        messagebox.showerror("错误", "必须输入API Key才能使用本软件")
        root.destroy()
        sys.exit(1)

def start_flask():
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)

def main():
    # 1. Get/Set API Key
    api_key = get_api_key()
    os.environ['DASHSCOPE_API_KEY'] = api_key
    
    # 2. Start Flask in a background thread
    t = threading.Thread(target=start_flask)
    t.daemon = True
    t.start()
    
    # Give Flask a moment to start
    time.sleep(1)
    
    # 3. Create window
    webview.create_window('账量-AI智能审票', 'http://127.0.0.1:5000', width=1280, height=800)
    webview.start()

if __name__ == '__main__':
    main()
