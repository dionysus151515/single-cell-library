"""
FlyCellAtlas 单细胞数据库 - Python版本
基于 Streamlit + Scanpy 实现
"""
import streamlit as st
import scanpy as sc
import pandas as pd
import numpy as np
from pathlib import Path
import yaml
from sc_analyzer import SingleCellAnalyzer

# 页面配置
st.set_page_config(
    page_title="FlyCellAtlas Database",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #666;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_dataset(file_path: str):
    """加载数据集（带缓存）"""
    try:
        adata = sc.read_h5ad(file_path)
        return adata
    except Exception as e:
        st.error(f"加载数据失败: {e}")
        return None

def load_config():
    """加载数据集配置"""
    config_file = Path("config.yaml")
    if config_file.exists():
        with open(config_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    return None

def main():
    # 标题
    st.markdown('<p class="main-header">🧬 FlyCellAtlas 单细胞数据库</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">基于 Python + Streamlit 构建</p>', unsafe_allow_html=True)
    st.markdown("---")

    # 加载配置
    config = load_config()
    if not config:
        st.error("未找到配置文件 config.yaml，请先创建配置文件")
        st.info("运行 `python create_config.py` 来生成配置文件")
        return

    # 侧边栏 - 数据集选择
    st.sidebar.title("📊 数据集选择")

    # 组织选择
    tissues = list(config['datasets'].keys())
    selected_tissue = st.sidebar.selectbox("选择组织", tissues)

    # 数据集选择
    datasets = config['datasets'][selected_tissue]
    dataset_names = [d['name'] for d in datasets]
    selected_dataset_name = st.sidebar.selectbox("选择数据集", dataset_names)

    # 获取选中的数据集信息
    selected_dataset = next(d for d in datasets if d['name'] == selected_dataset_name)

    # 加载数据
    with st.spinner(f"正在加载 {selected_dataset_name}..."):
        adata = load_dataset(selected_dataset['path'])

    if adata is None:
        return

    # 创建分析器
    analyzer = SingleCellAnalyzer(adata)

    # 显示数据集信息
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📈 数据集信息")
    st.sidebar.write(f"**细胞数量**: {adata.n_obs:,}")
    st.sidebar.write(f"**基因数量**: {adata.n_vars:,}")

    # 主界面 - 标签页
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 数据概览", "🗺️ 降维可视化", "🎨 特征图",
        "🎻 小提琴图", "🔬 差异分析", "📋 高表达基因"
    ])

    # Tab 1: 数据概览
    with tab1:
        st.header("数据概览")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("基本信息")
            info_df = pd.DataFrame({
                '属性': ['细胞数量', '基因数量', '组织', '技术平台'],
                '值': [
                    f"{adata.n_obs:,}",
                    f"{adata.n_vars:,}",
                    selected_tissue,
                    selected_dataset.get('platform', 'N/A')
                ]
            })
            st.dataframe(info_df, use_container_width=True, hide_index=True)

        with col2:
            st.subheader("可用的观测变量")
            obs_cols = analyzer.get_obs_columns()
            st.write(", ".join(obs_cols))

        st.subheader("细胞元数据预览")
        st.dataframe(adata.obs.head(20), use_container_width=True)

    # Tab 2: 降维可视化
    with tab2:
        st.header("降维可视化 (UMAP)")

        col1, col2 = st.columns([3, 1])

        with col2:
            obs_cols = analyzer.get_obs_columns()
            color_by = st.selectbox("着色变量", ["None"] + obs_cols, key="umap_color")
            point_size = st.slider("点大小", 1, 10, 3, key="umap_size")

        with col1:
            try:
                if color_by == "None":
                    fig = analyzer.plot_umap(size=point_size)
                else:
                    fig = analyzer.plot_umap(color_by=color_by, size=point_size)
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"绘图错误: {e}")

    # Tab 3: 特征图
    with tab3:
        st.header("基因表达特征图")

        col1, col2 = st.columns([3, 1])

        with col2:
            gene_list = analyzer.get_var_names()
            selected_gene = st.selectbox("选择基因", gene_list, key="feature_gene")
            point_size = st.slider("点大小", 1, 10, 3, key="feature_size")

        with col1:
            try:
                fig = analyzer.plot_feature(selected_gene, size=point_size)
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"绘图错误: {e}")

    # Tab 4: 小提琴图
    with tab4:
        st.header("小提琴图")

        col1, col2 = st.columns([3, 1])

        with col2:
            gene_list = analyzer.get_var_names()
            selected_genes = st.multiselect("选择基因（最多5个）", gene_list,
                                          max_selections=5, key="violin_genes")
            obs_cols = analyzer.get_obs_columns()
            group_by = st.selectbox("分组变量", obs_cols, key="violin_group")

        with col1:
            if selected_genes and group_by:
                try:
                    fig = analyzer.plot_violin(selected_genes, group_by)
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"绘图错误: {e}")
            else:
                st.info("请选择基因和分组变量")

    # Tab 5: 差异分析
    with tab5:
        st.header("差异基因分析")

        obs_cols = analyzer.get_obs_columns()
        group_by = st.selectbox("分组变量", obs_cols, key="deg_group")

        if group_by:
            unique_groups = adata.obs[group_by].unique()
            col1, col2 = st.columns(2)

            with col1:
                group1 = st.selectbox("组1", unique_groups, key="deg_group1")

            with col2:
                group2_options = ["rest (所有其他组)"] + list(unique_groups)
                group2 = st.selectbox("组2", group2_options, key="deg_group2")

            if st.button("运行差异分析", type="primary"):
                with st.spinner("正在计算差异基因..."):
                    try:
                        group2_val = None if group2 == "rest (所有其他组)" else group2
                        result_df = analyzer.find_markers(group_by, group1, group2_val)
                        st.success("分析完成！")
                        st.dataframe(result_df.head(50), use_container_width=True)

                        # 下载按钮
                        csv = result_df.to_csv(index=False)
                        st.download_button(
                            label="下载完整结果 (CSV)",
                            data=csv,
                            file_name=f"DEG_{group1}_vs_{group2}.csv",
                            mime="text/csv"
                        )
                    except Exception as e:
                        st.error(f"分析错误: {e}")

    # Tab 6: 高表达基因
    with tab6:
        st.header("高表达基因")

        col1, col2 = st.columns([3, 1])

        with col2:
            n_genes = st.slider("显示基因数量", 10, 100, 20, key="top_genes_n")
            obs_cols = analyzer.get_obs_columns()
            group_by = st.selectbox("分组变量（可选）", ["None"] + obs_cols, key="top_genes_group")

        with col1:
            try:
                if group_by == "None":
                    top_genes_df = analyzer.get_top_genes(n_genes=n_genes)
                else:
                    top_genes_df = analyzer.get_top_genes(n_genes=n_genes, group_by=group_by)

                st.dataframe(top_genes_df, use_container_width=True, hide_index=True)

                # 下载按钮
                csv = top_genes_df.to_csv(index=False)
                st.download_button(
                    label="下载结果 (CSV)",
                    data=csv,
                    file_name="top_expressed_genes.csv",
                    mime="text/csv"
                )
            except Exception as e:
                st.error(f"错误: {e}")

if __name__ == "__main__":
    main()
