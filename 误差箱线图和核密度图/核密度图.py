# -*- coding: utf-8 -*-
"""
Created on Mon Oct  9 21:31:23 2023

@author: 18203
"""

from pandas import DataFrame
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import os
import glob 
import time
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# 设置全局字体
warnings.filterwarnings('ignore')
# plt.rcParams['font.sans-serif'] = ['SimSun']  # 宋体用于中文
# plt.rcParams['font.family'] = 'sans-serif'    # 同时指定无衬线字体
# plt.rcParams['mathtext.fontset'] = 'custom'   # 数学公式字体
plt.rcParams['mathtext.rm'] = 'Times New Roman'
# plt.rcParams['mathtext.it'] = 'Times New Roman:italic'
# plt.rcParams['mathtext.bf'] = 'Times New Roman:bold'
plt.rcParams['axes.unicode_minus'] = False    # 解决负号显示问题

# 设置字体大小和加粗
font_prop = {
    'weight' : 'bold',
    'size'   : 20,
    'fontname': 'Times New Roman'
}

title_prop = {
    'weight' : 'bold',
    'size'   : 20,
    'fontname': 'Times New Roman'  # 标题特殊使用中文
}

# =============================================================================
# 处理 MYD04 数据
# =============================================================================
inpath = 'E:/MOD04匹配/第三步/All/'
outpath = 'E:/MOD04匹配/第三步/All/'

paths = glob.glob(inpath + "*.csv")
for path in paths:
    file = os.path.basename(path)
    df = pd.read_csv(path)
    
    # 检查列名是否存在
    if 'DB_AOD' not in df.columns or 'AERONET_AOD' not in df.columns:
        print(f"文件 {file} 缺少必要的列名，请检查列名是否为以下之一：")
        print("实际列名：", df.columns.tolist())
        continue  # 跳过当前文件
    
    # 转换列类型（不覆盖数据框）
    df['AERONET_AOD'] = pd.to_numeric(df['AERONET_AOD'], errors='coerce')
    df['DB_AOD'] = pd.to_numeric(df['DB_AOD'], errors='coerce')
    
    # 计算误差
    df['MODIS-AERONET_AOD'] = df['DB_AOD'] - df['AERONET_AOD']
    
    # 保存结果（可选）
    df.to_csv(outpath + 'DB_all_error_' + file, index=False, na_rep='NAN')
    
    # 统计误差
    data = df['MODIS-AERONET_AOD'].dropna()  # 去除NaN值
    meanerror = data.mean().round(4)
    AD = (sum(abs(data - meanerror))) / len(data)
    SD = np.sqrt(sum((data - meanerror)**2) / (len(data) - 1))

# =============================================================================
# 处理 MCD19A2 数据
# =============================================================================
inpath1 = 'E:/MCD19A2匹配/第三步/All/All/'
outpath1 = 'E:/MCD19A2匹配/第三步/All/All/'

paths1 = glob.glob(inpath1 + "*.csv")
for path1 in paths1:
    file1 = os.path.basename(path1)
    df1 = pd.read_csv(path1)
    
    # 检查列名是否存在
    if 'modis_aod' not in df1.columns or 'aeronet_aod' not in df1.columns:
        print(f"文件 {file1} 缺少必要的列名，请检查列名是否为以下之一：")
        print("实际列名：", df1.columns.tolist())
        continue  # 跳过当前文件
    
    # 转换列类型
    df1['aeronet_aod'] = pd.to_numeric(df1['aeronet_aod'], errors='coerce')
    df1['modis_aod'] = pd.to_numeric(df1['modis_aod'], errors='coerce')
    
    # 计算误差
    df1['MODIS-AERONET_AOD'] = df1['modis_aod'] - df1['aeronet_aod']

    # 保存结果（可选）
    df1.to_csv(outpath + 'MAIAC_all_error_' + file, index=False, na_rep='NAN')
    
    # 统计误差
    data1 = df1['MODIS-AERONET_AOD'].dropna()
    meanerror1 = data1.mean().round(4)
    AD1 = sum(abs(data1 - meanerror1)) / len(data1)
    SD1 = np.sqrt(sum((data1 - meanerror1)**2) / (len(data1) - 1))

# =============================================================================
# 绘制核密度图
# =============================================================================
plt.figure(figsize=(10, 6))
sns.kdeplot(data, label='DB', shade=True)
sns.kdeplot(data1, label='MAIAC', shade=True)

# 设置坐标轴
plt.axvline(x=0, color='black', linestyle='--', linewidth=1)
plt.xlabel('AOD Error (MODIS - AERONET)', fontdict=font_prop)
plt.ylabel('Density', fontdict=font_prop)  # 修改纵坐标名称

# 设置标题和图例
# plt.title('MODIS AOD偏差分布', **title_prop)
plt.legend(prop={
    'family': 'Times New Roman',
    'weight': 'bold',
    'size': 15
 })

# 设置刻度字体
ax = plt.gca()
for label in ax.get_xticklabels() + ax.get_yticklabels():
    label.set_fontproperties('Times New Roman')
    label.set_fontweight('bold')
    label.set_fontsize(18)

plt.axvline(x=0, color='black', linestyle='--', linewidth=1)
plt.xlabel('MODIS - AERONET AOD')
plt.ylabel('Density')
plt.legend()
# plt.savefig("C:/Users/18203/Desktop/核密度图.png", dpi=300, bbox_inches='tight')
plt.show()