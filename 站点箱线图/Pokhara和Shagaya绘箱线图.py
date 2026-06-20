# -*- coding: utf-8 -*-
"""
Created on Sun Jun 14 15:28:33 2026

@author: 18203
"""

# -*- coding: utf-8 -*-
"""
Created on Sun Sep 28 08:30:41 2025

@author: Lenovo
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sb
import numpy as np

# ========== 在这里插入全局字体设置 ==========
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.weight'] = 'bold'
plt.rcParams['font.size'] = 18
plt.rcParams['axes.labelsize'] = 18      # 可选
plt.rcParams['xtick.labelsize'] = 18
plt.rcParams['ytick.labelsize'] = 18
plt.rcParams['legend.fontsize'] = 18
# =========================================

# 定义两个文件夹路径...

# 定义两个文件夹路径
inpath1 = 'E:/MOD04匹配/第三步/site/All site error/'
inpath2 = 'E:/MCD19A2匹配/第三步/'  # 请替换为实际的另一个文件夹路径
outpath = 'E:/MOD04匹配/'

# 定义四个文件及其路径和列名信息
file_info = [
    {'path': inpath1, 'name': 'MYMO Pokhara.csv', 'aod_col': 'AERONET_AOD', 'label': 'DB Pokhara'},  # 请替换为实际文件名
    {'path': inpath1, 'name': 'Shagaya_park pi pei jie guo.csv', 'aod_col': 'AERONET_AOD', 'label': 'DB Shagaya_park'},  # 请替换为实际文件名
    {'path': inpath2, 'name': 'Pokhara All error.csv', 'aod_col': 'aeronet_aod', 'label': 'MAIAC Pokhara'},  # 请替换为实际文件名
    {'path': inpath2, 'name': 'Shagaya All error.csv', 'aod_col': 'aeronet_aod', 'label': 'MAIAC Shagaya_park'}   # 请替换为实际文件名
]

# 创建图形
fig, ax = plt.subplots(figsize=(12, 8), dpi=300)
plt.axhline(y=0, color='red', linestyle='--', linewidth=2)  # 画直线y=0 水平线

# 定义颜色和样式
colors = ['blue', 'green', 'orange', 'purple']
positions_offset = [-0.3, -0.1, 0.1, 0.3]  # 调整每个文件箱线图的位置
box_width = 0.15  # 箱线图宽度

# 处理每个文件
all_data_to_plot = []

for file_idx, file_info_item in enumerate(file_info):
    try:
        # 构建完整文件路径
        full_path = file_info_item['path'] + file_info_item['name']
        df = pd.read_csv(full_path)
        df = pd.DataFrame(df)
        
        # 根据不同的列名选择AOD数据
        aod_col = file_info_item['aod_col']
        
        # 只保留0-0.7的数据
        df_filtered = df[((df[aod_col] >= 0) & (df[aod_col] <= 0.7))]
        
        # 按0.1间隔分组 (0-0.1, 0.1-0.2, ..., 0.6-0.7)
        data_groups = []
        for i in range(7):  
            lower_bound = i * 0.1
            upper_bound = (i + 1) * 0.1
            
            # 处理边界情况
            if i == 0:
                # 第一组包含0
                df_group = df_filtered[((df_filtered[aod_col] >= lower_bound) & 
                                       (df_filtered[aod_col] < upper_bound))]
            else:
                df_group = df_filtered[((df_filtered[aod_col] > lower_bound) & 
                                       (df_filtered[aod_col] < upper_bound))]
            
            data_groups.append(df_group['MODIS-AERONET AOD'])
        
        # 存储数据用于绘图
        all_data_to_plot.append(data_groups)
        print(f"成功处理文件 {file_info_item['name']}: 总样本数 {len(df_filtered)}")
        
    except Exception as e:
        print(f"处理文件 {file_info_item['name']} 时出错: {e}")
        # 如果文件读取失败，添加空数据
        all_data_to_plot.append([pd.Series([]) for _ in range(7)])

# 绘制箱线图
for group_idx in range(7):  # 7个AOD区间
    for file_idx in range(len(file_info)):
        data = all_data_to_plot[file_idx][group_idx]
        if len(data) > 0:
            # 计算位置：基本位置 + 文件偏移量
            position = group_idx + 1 + positions_offset[file_idx]
            
            bp = ax.boxplot([data], 
                           positions=[position],
                           widths=box_width,
                           showmeans=True,
                           meanprops={'marker':'o', 'markerfacecolor':colors[file_idx], 
                                    'markeredgecolor':colors[file_idx], 'markersize':5},
                           medianprops={'color':'black', 'linewidth':'1.5'},
                           boxprops={'color':colors[file_idx], 'linewidth':1.5},
                           whiskerprops={'color':colors[file_idx], 'linewidth':1.5},
                           capprops={'color':colors[file_idx], 'linewidth':1.5},
                           showfliers=False,
                           patch_artist=True)
            
            # 填充箱体颜色（半透明）
            for box in bp['boxes']:
                box.set(facecolor=colors[file_idx], alpha=0.6)

# 设置x轴标签
x_labels = ['0-0.1', '0.1-0.2', '0.2-0.3', '0.3-0.4', '0.4-0.5', '0.5-0.6', '0.6-0.7']
ax.set_xticks(range(1, 8))
ax.set_xticklabels(x_labels)

plt.xlabel('AERONET AOD', fontsize=18, fontproperties='Times New Roman')
plt.ylabel('DB-AERONET AOD', fontsize=18, fontproperties='Times New Roman')

# 添加图例
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=colors[i], alpha=0.6, label=file_info[i]['label']) 
                   for i in range(len(file_info))]
ax.legend(handles=legend_elements, loc='best', fontsize=18)

# 添加网格以便更好地阅读
ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)

plt.tight_layout()
plt.savefig(outpath+'Combined_AOD_Comparison.png', dpi=300, bbox_inches='tight')
plt.show()

# 打印每个文件每个区间的数据统计信息
print("\n数据统计信息:")
print("="*60)
for file_idx, file_info_item in enumerate(file_info):
    print(f"\n{file_info_item['label']} ({file_info_item['name']}):")
    total_samples = 0
    for group_idx in range(7):
        data = all_data_to_plot[file_idx][group_idx]
        if len(data) > 0:
            lower_bound = group_idx * 0.1
            upper_bound = (group_idx + 1) * 0.1
            total_samples += len(data)
            print(f"  AOD {lower_bound:.1f}-{upper_bound:.1f}: {len(data)}个样本, "
                  f"均值: {data.mean():.3f}, 标准差: {data.std():.3f}")
        else:
            lower_bound = group_idx * 0.1
            upper_bound = (group_idx + 1) * 0.1
            print(f"  AOD {lower_bound:.1f}-{upper_bound:.1f}: 无数据")
    print(f"  总样本数: {total_samples}")

# 可选：保存处理后的数据
# 如果您需要保存处理后的数据用于其他分析
for file_idx, file_info_item in enumerate(file_info):
    # 创建一个新的DataFrame来保存分组数据
    grouped_data = []
    for group_idx in range(7):
        data = all_data_to_plot[file_idx][group_idx]
        lower_bound = group_idx * 0.1
        upper_bound = (group_idx + 1) * 0.1
        for value in data:
            grouped_data.append({
                'File': file_info_item['label'],
                'AOD_Range': f"{lower_bound:.1f}-{upper_bound:.1f}",
                'DB_AERONET_AOD': value
            })
    
    if grouped_data:
        df_save = pd.DataFrame(grouped_data)
        # 保存到CSV文件（可选）
        # df_save.to_csv(outpath + f"{file_info_item['name']}_grouped.csv", index=False)