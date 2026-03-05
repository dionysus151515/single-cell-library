"""
自动生成配置文件
扫描Data目录下的所有H5AD文件并生成config.yaml
"""
import yaml
from pathlib import Path
from typing import Dict, List

def scan_data_directory(data_dir: str = "Data") -> Dict:
    """
    扫描数据目录，生成配置字典

    Parameters:
    -----------
    data_dir : str
        数据目录路径
    """
    data_path = Path(data_dir)

    if not data_path.exists():
        print(f"错误: 数据目录 {data_dir} 不存在")
        print("请创建Data目录并按照以下结构组织文件:")
        print("""
Data/
├── Antenna/
│   ├── 10x/
│   │   └── s_fca_biohub_antenna_10x_processed.h5ad
│   └── Smart-seq2/
│       └── antenna_processed.h5ad
├── Body/
│   └── 10x/
│       └── s_fca_biohub_body_10x_processed.h5ad
...
        """)
        return None

    config = {
        'database_name': 'FlyCellAtlas Database',
        'description': '果蝇单细胞数据库 - Python版本',
        'datasets': {}
    }

    # 扫描所有组织目录
    for tissue_dir in sorted(data_path.iterdir()):
        if not tissue_dir.is_dir():
            continue

        tissue_name = tissue_dir.name
        config['datasets'][tissue_name] = []

        # 扫描该组织下的所有H5AD文件
        h5ad_files = list(tissue_dir.rglob("*_processed.h5ad"))

        for h5ad_file in h5ad_files:
            # 确定平台类型
            platform = "Unknown"
            if "10x" in str(h5ad_file) or "10×" in str(h5ad_file):
                platform = "10x Genomics"
            elif "smart-seq2" in str(h5ad_file).lower() or "smartseq2" in str(h5ad_file).lower():
                platform = "Smart-seq2"

            dataset_info = {
                'name': h5ad_file.stem.replace('_processed', ''),
                'path': str(h5ad_file),
                'platform': platform,
                'description': f'{tissue_name} - {platform}'
            }

            config['datasets'][tissue_name].append(dataset_info)

        print(f"找到 {len(config['datasets'][tissue_name])} 个数据集: {tissue_name}")

    return config

def save_config(config: Dict, output_file: str = "config.yaml"):
    """保存配置到YAML文件"""
    with open(output_file, 'w', encoding='utf-8') as f:
        yaml.dump(config, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
    print(f"\n配置文件已保存到: {output_file}")

if __name__ == "__main__":
    print("正在扫描数据目录...")
    config = scan_data_directory("Data")

    if config and config['datasets']:
        save_config(config)
        print("\n配置文件生成成功！")
        print(f"共找到 {len(config['datasets'])} 个组织的数据")

        # 显示统计信息
        total_datasets = sum(len(datasets) for datasets in config['datasets'].values())
        print(f"总数据集数量: {total_datasets}")

        print("\n现在可以运行应用程序:")
        print("  streamlit run app.py")
    else:
        print("\n未找到数据文件，请先准备数据")
