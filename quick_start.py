"""
快速启动脚本 - 检查环境并启动应用
"""
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    print("检查Python版本...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python版本过低: {version.major}.{version.minor}.{version.micro}")
        print("   需要 Python 3.8 或更高版本")
        return False

def check_dependencies():
    """检查依赖包"""
    print("\n检查依赖包...")
    required_packages = [
        'streamlit', 'scanpy', 'anndata', 'pandas',
        'numpy', 'plotly', 'matplotlib', 'seaborn'
    ]

    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (未安装)")
            missing.append(package)

    return len(missing) == 0, missing

def check_data_directory():
    """检查数据目录"""
    print("\n检查数据目录...")
    data_dir = Path("Data")

    if not data_dir.exists():
        print("❌ Data 目录不存在")
        print("\n请创建 Data 目录并下载数据:")
        print("  mkdir Data")
        print("  # 然后从 FlyCellAtlas 下载 H5AD 文件")
        return False

    h5ad_files = list(data_dir.rglob("*.h5ad"))
    if len(h5ad_files) == 0:
        print("❌ Data 目录中没有 H5AD 文件")
        return False

    print(f"✅ 找到 {len(h5ad_files)} 个 H5AD 文件")

    # 检查是否有处理过的文件
    processed_files = [f for f in h5ad_files if '_processed' in f.name]
    if len(processed_files) == 0:
        print("⚠️  未找到处理过的文件 (*_processed.h5ad)")
        print("   建议运行: python preprocess_data.py")
    else:
        print(f"✅ 找到 {len(processed_files)} 个处理过的文件")

    return True

def check_config():
    """检查配置文件"""
    print("\n检查配置文件...")
    config_file = Path("config.yaml")

    if not config_file.exists():
        print("❌ config.yaml 不存在")
        print("   运行: python create_config.py")
        return False

    print("✅ config.yaml 存在")
    return True

def install_dependencies():
    """安装依赖"""
    print("\n正在安装依赖包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ 依赖安装完成")
        return True
    except subprocess.CalledProcessError:
        print("❌ 依赖安装失败")
        return False

def main():
    print("=" * 60)
    print("FlyCellAtlas 单细胞数据库 - 快速启动检查")
    print("=" * 60)

    # 检查Python版本
    if not check_python_version():
        print("\n❌ 环境检查失败: Python版本不符合要求")
        return

    # 检查依赖
    deps_ok, missing = check_dependencies()
    if not deps_ok:
        print(f"\n⚠️  缺少依赖包: {', '.join(missing)}")
        response = input("是否现在安装? (y/n): ")
        if response.lower() == 'y':
            if not install_dependencies():
                return
        else:
            print("\n请手动安装依赖:")
            print("  pip install -r requirements.txt")
            return

    # 检查数据目录
    if not check_data_directory():
        print("\n❌ 环境检查失败: 数据目录问题")
        print("\n后续步骤:")
        print("1. 创建 Data 目录")
        print("2. 从 FlyCellAtlas 下载 H5AD 文件")
        print("3. 运行 python preprocess_data.py")
        print("4. 运行 python create_config.py")
        return

    # 检查配置文件
    if not check_config():
        print("\n⚠️  配置文件不存在")
        response = input("是否现在生成配置文件? (y/n): ")
        if response.lower() == 'y':
            try:
                subprocess.check_call([sys.executable, "create_config.py"])
            except subprocess.CalledProcessError:
                print("❌ 配置文件生成失败")
                return
        else:
            print("\n请手动生成配置文件:")
            print("  python create_config.py")
            return

    # 所有检查通过
    print("\n" + "=" * 60)
    print("✅ 环境检查完成！所有条件满足")
    print("=" * 60)

    print("\n启动应用:")
    print("  streamlit run app.py")
    print("\n或者局域网访问:")
    print("  streamlit run app.py --server.address 0.0.0.0 --server.port 8501")

    response = input("\n是否现在启动应用? (y/n): ")
    if response.lower() == 'y':
        print("\n正在启动应用...")
        try:
            subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
        except KeyboardInterrupt:
            print("\n应用已停止")

if __name__ == "__main__":
    main()
