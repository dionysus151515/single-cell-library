"""
数据预处理脚本 - 提取H5AD文件的raw数据
对应原文的 s2. 数据预处理
"""
import scanpy as sc
import pathlib
import os
from typing import List

def process_h5ad_files(data_dir: str) -> None:
    """
    处理所有H5AD文件，提取raw数据

    Parameters:
    -----------
    data_dir : str
        数据目录路径
    """
    data_path = pathlib.Path(data_dir)
    h5ad_files = list(data_path.rglob("*.h5ad"))

    print(f"找到 {len(h5ad_files)} 个H5AD文件")

    for h5ad_file in h5ad_files:
        # 跳过已处理的文件
        if '_processed' in h5ad_file.name:
            continue

        print(f"\n处理文件: {h5ad_file}")

        try:
            # 读取数据
            adata = sc.read_h5ad(h5ad_file)
            print(f"  原始数据形状: {adata.shape}")

            # 生成新文件名
            new_filename = h5ad_file.stem + '_processed.h5ad'
            output_path = h5ad_file.parent / new_filename

            # 如果存在raw数据，使用raw数据
            if adata.raw is not None:
                print("  使用raw数据")
                adata = adata.raw.to_adata()
            else:
                print("  未找到raw数据，使用原始数据")

            print(f"  处理后数据形状: {adata.shape}")

            # 保存处理后的数据
            adata.write(output_path)
            print(f"  已保存: {output_path}")

        except Exception as e:
            print(f"  错误: {e}")
            continue

if __name__ == "__main__":
    # 设置数据目录
    data_dir = "Data"  # 修改为你的数据目录

    if not os.path.exists(data_dir):
        print(f"错误: 数据目录 {data_dir} 不存在")
        print("请创建Data目录并按照以下结构组织文件:")
        print("""
Data/
├── Antenna/
│   ├── 10x/
│   │   └── s_fca_biohub_antenna_10x.h5ad
│   └── Smart-seq2/
│       └── antenna.h5ad
├── Body/
│   └── 10x/
│       └── s_fca_biohub_body_10x.h5ad
...
        """)
    else:
        process_h5ad_files(data_dir)
