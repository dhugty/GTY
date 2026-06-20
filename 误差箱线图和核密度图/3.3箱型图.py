#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Mar 29 16:04:14 2023
@author: weixin
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import rcParams

# 设置全局字体
plt.rcParams['font.sans-serif'] = ['Times New Roman']  # 宋体
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.unicode_minus'] = False  # 正常显示负号

# =============================================================================
# 数据加载与预处理
# =============================================================================
inpath = 'E:/MCD19A2匹配/第三步/All/'
df = pd.read_csv(inpath + "18-22 All pi pei jie guo all error.csv")

# 关键列存在性检查
required_columns = ['aeronet_aod', 'MODIS-AERONET_AOD']
if not all(col in df.columns for col in required_columns):
    missing = [col for col in required_columns if col not in df.columns]
    raise KeyError(f"CSV文件中缺少必要列: {missing}")

# 转换数据类型并处理无效值
df['modis_aod'] = pd.to_numeric(df['modis_aod'], errors='coerce')
df['MODIS-AERONET_AOD'] = pd.to_numeric(df['MODIS-AERONET_AOD'], errors='coerce')
df = df.dropna(subset=required_columns)  # 删除包含NaN的行

# =============================================================================
# 使用pd.cut自动分箱
# =============================================================================
# 定义分箱区间
bins = [0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 
        1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.4, 3.2]
labels = ['0.2', '0.3', '0.4', '0.5', '0.6', '0.7', '0.8', '0.9', 
          '1.0', '1.1', '1.2', '1.3', '1.4', '1.5', '1.6', '1.7', 
          '1.8', '1.9', '2.4','3.2']

# 执行分箱操作
df['aod_bin'] = pd.cut(df['modis_aod'], bins=bins, labels=labels, include_lowest=True)

# 按分箱分组并收集数据
boxplot_data = []
valid_labels = []
for label in labels:
    bin_data = df[df['aod_bin'] == label]['MODIS-AERONET_AOD']
    if not bin_data.empty:
        boxplot_data.append(bin_data)
        valid_labels.append(label)

# =============================================================================
# 可视化
# =============================================================================
fig, ax = plt.subplots(figsize=(8, 6), dpi=300)
plt.axhline(y=0, color='red', linestyle='--', linewidth=2)

# 绘制箱线图
ax.boxplot(boxplot_data,
           showmeans=True,
           medianprops={'color': 'black', 'linewidth': 1.5},
           meanprops={'marker': 'o', 'markersize': 4},
           showfliers=False,
           labels=valid_labels)

# 设置坐标轴
plt.xticks(rotation=45)
plt.yticks(np.arange(-1, 2, 0.5))
plt.xlabel('AERONET AOD', fontsize=20, fontweight='bold', fontname='Times New Roman')
plt.ylabel('MAIAC-AERONET AOD', fontsize=20, fontweight='bold', fontname='Times New Roman')

# 设置刻度字体
for label in ax.get_xticklabels() + ax.get_yticklabels():
    label.set_fontproperties('Times New Roman')
    label.set_fontsize(20)
    label.set_fontweight('bold')

plt.tight_layout()
plt.savefig("C:/Users/18203/Desktop/MAIAC AOD误差箱线图.png", dpi=300, bbox_inches='tight')
plt.show()