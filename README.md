# FlyCellAtlas 单细胞数据库 - Python实现

基于 Python + Streamlit + Scanpy 构建的单细胞数据库，复现原文的R语言实现。

## 项目特点

- ✅ **纯Python实现** - 使用 Scanpy 替代 Seurat
- ✅ **交互式Web界面** - 基于 Streamlit 构建
- ✅ **完整可视化功能** - UMAP、特征图、小提琴图、点图等
- ✅ **差异基因分析** - 支持组间差异分析
- ✅ **易于部署** - 无需复杂配置
- ✅ **数据本地化** - 完全离线运行

## 环境要求

- Python 3.8+
- 建议使用 conda 环境

## 安装步骤

### 1. 创建虚拟环境

```bash
conda create -n flycell python=3.10
conda activate flycell
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

## 数据准备

### 1. 下载数据

从 [FlyCellAtlas](https://flycellatlas.org/) 下载 H5AD 格式的数据文件。

推荐使用下载工具：
- Windows: Neat Download Manager
- Linux: wget 或 aria2c

### 2. 组织数据目录

按照以下结构组织数据：

```
Data/
├── Antenna/
│   ├── 10x/
│   │   └── s_fca_biohub_antenna_10x.h5ad
│   └── Smart-seq2/
│       └── antenna.h5ad
├── Body/
│   └── 10x/
│       └── s_fca_biohub_body_10x.h5ad
├── Bodywall/
│   ├── 10x/
│   │   └── s_fca_biohub_body_wall_10x.h5ad
│   └── Smart-seq2/
│       └── body_wall.h5ad
└── Wing/
    ├── 10x/
    │   └── s_fca_biohub_wing_10x.h5ad
    └── Smart-seq2/
        └── wing.h5ad
```

### 3. 数据预处理

提取 H5AD 文件中的 raw 数据：

```bash
python preprocess_data.py
```

这会生成 `*_processed.h5ad` 文件，包含完整的基因表达矩阵。

### 4. 生成配置文件

自动扫描数据目录并生成配置：

```bash
python create_config.py
```

这会创建 `config.yaml` 文件，包含所有数据集的信息。

## 运行应用

### 本地运行

```bash
streamlit run app.py
```

应用会在浏览器中自动打开，默认地址：`http://localhost:8501`

### 局域网访问

```bash
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

其他设备可通过 `http://your-ip:8501` 访问。

## 功能说明

### 1. 数据概览
- 查看数据集基本信息
- 浏览细胞元数据
- 查看可用的观测变量

### 2. 降维可视化 (UMAP)
- 交互式 UMAP 图
- 支持按不同变量着色
- 可调节点大小

### 3. 特征图
- 查看单个基因的表达分布
- 在 UMAP 空间中可视化
- 支持所有基因查询

### 4. 小提琴图
- 比较不同组间的基因表达
- 支持多基因同时展示
- 显示表达分布和统计信息

### 5. 差异基因分析
- 组间差异基因检测
- 使用 Wilcoxon 秩和检验
- 结果可下载为 CSV

### 6. 高表达基因
- 查看全局或分组的高表达基因
- 可调节显示数量
- 结果可导出

## 与原文R实现的对比

| 功能 | R版本 (SeuratExplorerServer) | Python版本 (本项目) |
|------|------------------------------|---------------------|
| 数据格式 | Seurat对象 (.rds/.qs2) | AnnData对象 (.h5ad) |
| Web框架 | Shiny | Streamlit |
| 分析引擎 | Seurat | Scanpy |
| 降维可视化 | ✅ | ✅ |
| 特征图 | ✅ | ✅ |
| 小提琴图 | ✅ | ✅ |
| 点图 | ✅ | ✅ |
| 差异分析 | ✅ | ✅ |
| 用户认证 | ✅ | 可选 |
| 部署难度 | 中等 | 简单 |

## 高级配置

### 添加用户认证

如果需要添加用户认证，可以使用 `streamlit-authenticator`：

```python
import streamlit_authenticator as stauth

# 在 app.py 开头添加
authenticator = stauth.Authenticate(
    credentials,
    'flycell_app',
    'auth_key',
    cookie_expiry_days=30
)

name, authentication_status, username = authenticator.login('Login', 'main')

if authentication_status:
    # 主应用代码
    main()
elif authentication_status == False:
    st.error('用户名或密码错误')
elif authentication_status == None:
    st.warning('请输入用户名和密码')
```

### 自定义配置

编辑 `config.yaml` 文件来自定义数据集信息：

```yaml
database_name: FlyCellAtlas Database
description: 果蝇单细胞数据库 - Python版本
datasets:
  Antenna:
    - name: antenna_10x
      path: Data/Antenna/10x/s_fca_biohub_antenna_10x_processed.h5ad
      platform: 10x Genomics
      description: Antenna - 10x Genomics
```

## 部署到服务器

### 使用 Docker

创建 `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

构建并运行：

```bash
docker build -t flycell-app .
docker run -p 8501:8501 -v $(pwd)/Data:/app/Data flycell-app
```

### 使用 systemd (Linux)

创建服务文件 `/etc/systemd/system/flycell.service`:

```ini
[Unit]
Description=FlyCellAtlas Streamlit App
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/project
ExecStart=/path/to/conda/envs/flycell/bin/streamlit run app.py --server.address 0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl enable flycell
sudo systemctl start flycell
```

## 常见问题

### Q: 数据加载很慢怎么办？
A:
- 确保使用了 `_processed.h5ad` 文件
- 考虑增加服务器内存
- 使用 SSD 存储数据

### Q: 如何添加新的数据集？
A:
1. 将新的 H5AD 文件放入相应的组织目录
2. 运行 `python preprocess_data.py` 处理数据
3. 运行 `python create_config.py` 更新配置
4. 重启应用

### Q: 支持哪些数据格式？
A: 目前支持 H5AD (AnnData) 格式。如果有其他格式（如 Seurat 的 RDS），需要先转换为 H5AD。

### Q: 如何导出分析结果？
A: 每个分析模块都提供了下载按钮，可以导出为 CSV 格式。

## 性能优化建议

1. **使用缓存** - Streamlit 自动缓存数据加载
2. **预计算** - 提前计算 UMAP、PCA 等降维结果并保存在 H5AD 中
3. **数据压缩** - H5AD 文件支持压缩，可以减小文件大小
4. **增量加载** - 对于超大数据集，考虑分批加载

## 项目结构

```
.
├── app.py                  # 主应用程序
├── sc_analyzer.py          # 单细胞分析工具类
├── preprocess_data.py      # 数据预处理脚本
├── create_config.py        # 配置文件生成脚本
├── requirements.txt        # Python依赖
├── config.yaml            # 数据集配置（自动生成）
├── Data/                  # 数据目录
│   ├── Antenna/
│   ├── Body/
│   └── ...
└── README.md              # 本文件
```

## 参考资料

- [Scanpy 文档](https://scanpy.readthedocs.io/)
- [Streamlit 文档](https://docs.streamlit.io/)
- [AnnData 格式说明](https://anndata.readthedocs.io/)
- [原文 GitHub](https://github.com/fentouxungui/FlyCellAtlas-SES)

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题，请提交 Issue 或联系维护者。
