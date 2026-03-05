"""
单细胞数据分析工具类
提供数据加载、可视化等功能
"""
import scanpy as sc
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional, List, Tuple
import anndata as ad

class SingleCellAnalyzer:
    """单细胞数据分析器"""

    def __init__(self, adata: ad.AnnData):
        self.adata = adata

    def get_obs_columns(self) -> List[str]:
        """获取所有观测变量列名"""
        return list(self.adata.obs.columns)

    def get_var_names(self) -> List[str]:
        """获取所有基因名称"""
        return list(self.adata.var_names)

    def plot_umap(self, color_by: str = None, size: int = 3) -> go.Figure:
        """
        绘制UMAP降维图

        Parameters:
        -----------
        color_by : str
            用于着色的变量名
        size : int
            点的大小
        """
        if 'X_umap' not in self.adata.obsm:
            sc.tl.umap(self.adata)

        umap_coords = self.adata.obsm['X_umap']
        df = pd.DataFrame({
            'UMAP_1': umap_coords[:, 0],
            'UMAP_2': umap_coords[:, 1]
        })

        if color_by and color_by in self.adata.obs.columns:
            df[color_by] = self.adata.obs[color_by].values
            fig = px.scatter(df, x='UMAP_1', y='UMAP_2', color=color_by,
                           title=f'UMAP - colored by {color_by}',
                           width=800, height=600)
        else:
            fig = px.scatter(df, x='UMAP_1', y='UMAP_2',
                           title='UMAP',
                           width=800, height=600)

        fig.update_traces(marker=dict(size=size))
        return fig

    def plot_feature(self, gene: str, size: int = 3) -> go.Figure:
        """
        绘制基因表达特征图

        Parameters:
        -----------
        gene : str
            基因名称
        size : int
            点的大小
        """
        if gene not in self.adata.var_names:
            raise ValueError(f"基因 {gene} 不在数据中")

        if 'X_umap' not in self.adata.obsm:
            sc.tl.umap(self.adata)

        umap_coords = self.adata.obsm['X_umap']
        gene_expr = self.adata[:, gene].X.toarray().flatten() if hasattr(self.adata.X, 'toarray') else self.adata[:, gene].X.flatten()

        df = pd.DataFrame({
            'UMAP_1': umap_coords[:, 0],
            'UMAP_2': umap_coords[:, 1],
            'Expression': gene_expr
        })

        fig = px.scatter(df, x='UMAP_1', y='UMAP_2', color='Expression',
                       title=f'Feature Plot - {gene}',
                       color_continuous_scale='Viridis',
                       width=800, height=600)

        fig.update_traces(marker=dict(size=size))
        return fig

    def plot_violin(self, genes: List[str], group_by: str) -> go.Figure:
        """
        绘制小提琴图

        Parameters:
        -----------
        genes : List[str]
            基因列表
        group_by : str
            分组变量
        """
        if group_by not in self.adata.obs.columns:
            raise ValueError(f"分组变量 {group_by} 不在数据中")

        data_list = []
        for gene in genes:
            if gene not in self.adata.var_names:
                continue

            gene_expr = self.adata[:, gene].X.toarray().flatten() if hasattr(self.adata.X, 'toarray') else self.adata[:, gene].X.flatten()
            groups = self.adata.obs[group_by].values

            for group in np.unique(groups):
                mask = groups == group
                data_list.append({
                    'Gene': gene,
                    'Group': str(group),
                    'Expression': gene_expr[mask]
                })

        # 展开数据
        plot_data = []
        for item in data_list:
            for val in item['Expression']:
                plot_data.append({
                    'Gene': item['Gene'],
                    'Group': item['Group'],
                    'Expression': val
                })

        df = pd.DataFrame(plot_data)
        fig = px.violin(df, x='Gene', y='Expression', color='Group',
                       title=f'Violin Plot - grouped by {group_by}',
                       box=True, points='outliers',
                       width=800, height=600)
        return fig

    def plot_dotplot(self, genes: List[str], group_by: str) -> go.Figure:
        """
        绘制点图

        Parameters:
        -----------
        genes : List[str]
            基因列表
        group_by : str
            分组变量
        """
        if group_by not in self.adata.obs.columns:
            raise ValueError(f"分组变量 {group_by} 不在数据中")

        groups = self.adata.obs[group_by].values
        unique_groups = np.unique(groups)

        mean_expr = []
        pct_expr = []

        for gene in genes:
            if gene not in self.adata.var_names:
                continue

            gene_expr = self.adata[:, gene].X.toarray().flatten() if hasattr(self.adata.X, 'toarray') else self.adata[:, gene].X.flatten()

            for group in unique_groups:
                mask = groups == group
                group_expr = gene_expr[mask]
                mean_expr.append(np.mean(group_expr))
                pct_expr.append(np.sum(group_expr > 0) / len(group_expr) * 100)

        df = pd.DataFrame({
            'Gene': np.repeat(genes, len(unique_groups)),
            'Group': np.tile(unique_groups, len(genes)),
            'Mean_Expression': mean_expr,
            'Percent_Expressed': pct_expr
        })

        fig = px.scatter(df, x='Gene', y='Group', size='Percent_Expressed',
                        color='Mean_Expression', color_continuous_scale='Reds',
                        title='Dot Plot',
                        width=800, height=600)
        return fig

    def get_top_genes(self, n_genes: int = 20, group_by: str = None) -> pd.DataFrame:
        """
        获取高表达基因

        Parameters:
        -----------
        n_genes : int
            返回的基因数量
        group_by : str
            分组变量（可选）
        """
        if group_by and group_by in self.adata.obs.columns:
            # 按组计算
            groups = self.adata.obs[group_by].unique()
            results = []

            for group in groups:
                mask = self.adata.obs[group_by] == group
                subset = self.adata[mask, :]
                mean_expr = np.array(subset.X.mean(axis=0)).flatten()
                top_indices = np.argsort(mean_expr)[-n_genes:][::-1]

                for idx in top_indices:
                    results.append({
                        'Group': group,
                        'Gene': self.adata.var_names[idx],
                        'Mean_Expression': mean_expr[idx]
                    })

            return pd.DataFrame(results)
        else:
            # 全局计算
            mean_expr = np.array(self.adata.X.mean(axis=0)).flatten()
            top_indices = np.argsort(mean_expr)[-n_genes:][::-1]

            return pd.DataFrame({
                'Gene': self.adata.var_names[top_indices],
                'Mean_Expression': mean_expr[top_indices]
            })

    def find_markers(self, group_by: str, group1: str, group2: str = None) -> pd.DataFrame:
        """
        差异基因分析

        Parameters:
        -----------
        group_by : str
            分组变量
        group1 : str
            第一组
        group2 : str
            第二组（可选，如果为None则与其他所有组比较）
        """
        if group_by not in self.adata.obs.columns:
            raise ValueError(f"分组变量 {group_by} 不在数据中")

        # 使用scanpy的rank_genes_groups
        sc.tl.rank_genes_groups(self.adata, group_by, groups=[group1],
                               reference=group2 if group2 else 'rest',
                               method='wilcoxon')

        # 提取结果
        result = sc.get.rank_genes_groups_df(self.adata, group=group1)
        return result
