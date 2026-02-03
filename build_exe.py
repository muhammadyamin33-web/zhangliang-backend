import PyInstaller.__main__
import os
import shutil
import sys

def build():
    # Get current directory
    work_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Clean up previous build/dist folders
    dist_dir = os.path.join(work_dir, 'dist')
    build_dir = os.path.join(work_dir, 'build')
    
    if os.path.exists(dist_dir):
        print(f"Cleaning {dist_dir}...")
        shutil.rmtree(dist_dir)
    if os.path.exists(build_dir):
        print(f"Cleaning {build_dir}...")
        shutil.rmtree(build_dir)

    # Define paths for data
    # Note: on Windows, use ; as separator
    sep = ';' if os.name == 'nt' else ':'
    
    static_src = os.path.join(work_dir, 'static')
    uploads_src = os.path.join(work_dir, 'uploads')
    
    # Verify static folder exists (User step check)
    if not os.path.exists(static_src):
        print("WARNING: 'static' folder not found. Did you copy zhangliang-frontend/build to zhangliang-backend/static?")
        # Create empty to prevent build failure if strict, but warn user
        os.makedirs(static_src, exist_ok=True)
        
    if not os.path.exists(uploads_src):
        os.makedirs(uploads_src, exist_ok=True)

    print("Starting PyInstaller build...")
    
    PyInstaller.__main__.run([
        os.path.join(work_dir, 'desktop.py'),
        '--name=账量',
        '--onefile',
        '--windowed',
        f'--add-data={static_src}{sep}static',
        f'--add-data={uploads_src}{sep}uploads',
        '--clean',
        '--noconfirm',
        # Common hidden imports for Flask/SQLAlchemy often needed
        '--hidden-import=engineio.async_drivers.threading', 
    ])
    
    print("Build finished successfully!")
    print(f"Executable located at: {os.path.join(dist_dir, '账量.exe')}")

if __name__ == "__main__":
    build()
