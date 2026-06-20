# -*- coding: utf-8 -*-
"""
Created on Sun Jun 14 16:46:17 2026

@author: 18203
"""

# -*- coding: utf-8 -*-
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import rcParams

# ========== 可调节参数 ==========
FONT_FAMILY = 'Times New Roman'
FONT_SIZE = 18
FIGURE_SIZE = (15, 6)
MARKER_SIZE = 5
LINE_WIDTH = 1.5
# ================================

rcParams.update({
    'font.family': FONT_FAMILY,
    'font.weight': 'bold',
    'font.size': FONT_SIZE,
    'axes.labelweight': 'bold',
    'axes.titleweight': 'bold',
    'legend.fontsize': FONT_SIZE,
    'xtick.labelsize': FONT_SIZE,
    'ytick.labelsize': FONT_SIZE,
})

# 1. 读取数据
inpath = 'E:/MOD04匹配/'
df = pd.read_csv(inpath + 'monthly_avg.csv')

# 2. 按年月排序，生成序号
df = df.sort_values(['year', 'month']).reset_index(drop=True)
df['time_idx'] = range(len(df))

# 3. 找到每个年份一月的位置
jan_positions = []
jan_labels = []
for year in sorted(df['year'].unique()):
    mask = (df['year'] == year) & (df['month'] == 1)
    if mask.any():
        idx = df.loc[mask, 'time_idx'].iloc[0]
        jan_positions.append(idx)
        jan_labels.append(f"{year}-01")

# 4. 指定目标列和自定义图例标签
aod_columns = ['AERONET_AOD_ALL', 'DB_AOD', 'modis_aod']        # 实际列名
legend_labels = ['AERONET AOD Mean', 'DB AOD Mean', 'MAIAC AOD Mean'] # 自定义显示名称

# 5. 绘图
fig, ax = plt.subplots(figsize=FIGURE_SIZE)
colors = ['blue', 'red', 'green', 'orange', 'purple']

for i, col in enumerate(aod_columns):
    ax.plot(df['time_idx'], df[col],
            marker='o', markersize=MARKER_SIZE,
            linestyle='-', linewidth=LINE_WIDTH,
            color=colors[i % len(colors)],
            label=legend_labels[i])   # 关键：使用自定义标签

# 6. 固定横坐标
ax.set_xticks(jan_positions)
ax.set_xticklabels(jan_labels, rotation=0, ha='center')
ax.set_xlim(-0.5, df['time_idx'].max() + 0.5)

# 7. 坐标轴标签和标题
ax.set_xlabel('Time', fontsize=FONT_SIZE+1, fontweight='bold')
ax.set_ylabel('AOD', fontsize=FONT_SIZE+1, fontweight='bold')
ax.set_title('AOD Time Series', fontsize=FONT_SIZE+2, fontweight='bold')

# 8. 图例：可自定义标题
ax.legend(loc='upper right', prop={'weight': 'bold'})

# ax.grid(True, linestyle='--', alpha=0.6)

# 9. 保存
outpath = 'E:/MOD04匹配/'
plt.savefig(outpath + 'AOD时间序列.png', dpi=300, bbox_inches='tight')
plt.show()