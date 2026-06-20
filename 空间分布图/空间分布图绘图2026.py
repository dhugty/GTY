# -*- coding: utf-8 -*-
"""
Created on Sun Jun 14 17:19:40 2026

@author: 18203
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from cartopy.io.shapereader import Reader
import matplotlib.ticker as mticker
import matplotlib.colors as mcolors
import numpy as np
import pandas as pd
from matplotlib import rcParams
import warnings
import glob
import os
from collections import defaultdict
import matplotlib.gridspec as gridspec

warnings.filterwarnings('ignore')

# ==================== 用户配置区 ====================
outpath = "E:/DB和MAIAC对比空间分布图/"
file_pattern = "D:/MODIS read/网格化/绘图/*.csv"
os.makedirs(outpath, exist_ok=True)

# ---- 字体与大小 ----
FONT_SIZE = 18
FONT_FAMILY = 'Times New Roman'
FONT_WEIGHT = 'bold'

# ---- 自定义标题字典（示例，请替换为实际文件名）----
# 键为不含路径和扩展名的文件名，值为要显示的标题（可包含换行）
custom_titles = {
    "DB_Spring":   "DB Spring",
    "DB_Summer":   "DB Summer",
    "DB_Autumn":   "DB Autumn",
    "DB_Winter":   "DB Winter",
    "MAIAC_Spring":"MAIAC Spring",
    "MAIAC_Summer":"MAIAC Summer",
    "MAIAC_Autumn":"MAIAC Autumn",
    "MAIAC_Winter":"MAIAC Winter",
    "diff_result_Spring": "MAIAC-DB Spring",
    "diff_result_Summer": "MAIAC-DB Summer",
    "diff_result_Autumn": "MAIAC-DB Autumn",
    "diff_result_Winter": "MAIAC-DB Winter",
}

# ---- 季节顺序 ----
season_order = {"Spring":0, "Summer":1, "Autumn":2, "Winter":3}
season_keys = list(season_order.keys())

# ---- Colorbar 配置 ----
cbar_left_rect  = [0.05, 0.15, 0.03, 0.7]
cbar_right_rect = [0.89, 0.15, 0.03, 0.7]
cbar_left_ticks_position = 'left'
cbar_right_ticks_position = 'right'

# ---- GridSpec 布局（紧凑） ----
gs_left   = 0.12
gs_right  = 0.88
gs_top    = 0.92
gs_bottom = 0.10
gs_hspace = 0.01    # 垂直间隙，非常小
gs_wspace = 0.05    # 水平间隙

# 其他参数
variables = [
    {'column': 'DB_AOD', 'label': 'AOD (DB)',    'type': 'aod'},
    {'column': 'aod',    'label': 'AOD (MAIAC)', 'type': 'aod'},
    {'column': 'diff',   'label': 'AOD (MAIAC-DB)', 'type': 'diff'}
]

region = [46, 97, 23, 53.6]
lon = np.linspace(46, 97, 205)
lat = np.linspace(23, 56, 133)

# 全局字体设置
rcParams['font.family'] = FONT_FAMILY
rcParams['font.size'] = FONT_SIZE
rcParams['font.weight'] = FONT_WEIGHT
rcParams['axes.labelweight'] = FONT_WEIGHT
rcParams['axes.titleweight'] = FONT_WEIGHT
rcParams['mathtext.fontset'] = 'stix'
rcParams['axes.unicode_minus'] = False

# ==================== 辅助函数 ====================
def get_season_key(filename):
    basename = os.path.basename(filename).replace('.csv', '')
    parts = basename.split('_')
    for part in parts:
        if part in season_keys:
            return season_order[part]
    return 999

# ==================== 读取并匹配文件 ====================
file_list = glob.glob(file_pattern)
if not file_list:
    raise FileNotFoundError(f"未找到文件: {file_pattern}")

valid_files = []
for fp in file_list:
    try:
        cols = pd.read_csv(fp, nrows=0).columns.tolist()
        matched = None
        for v in variables:
            if v['column'] in cols:
                matched = v
                break
        if matched:
            valid_files.append((fp, matched))
    except Exception as e:
        print(f"读取失败 {fp}: {e}")

if not valid_files:
    raise RuntimeError("没有有效文件")

# 按文件名前两个字母分组
groups = defaultdict(list)
for fp, var in valid_files:
    key = os.path.basename(fp)[:2]
    groups[key].append((fp, var))

for key in groups:
    groups[key].sort(key=lambda x: get_season_key(x[0]))

sorted_keys = sorted(groups.keys())
ncols = len(sorted_keys)
nrows = max(len(v) for v in groups.values())
print(f"分组: {sorted_keys}，{ncols}列 x {nrows}行")

# ==================== 创建画布 ====================
fig = plt.figure(figsize=(ncols * 5, nrows * 4), dpi=300)
# 创建 GridSpec，设置紧凑参数
gs = gridspec.GridSpec(nrows, ncols, figure=fig,
                       left=gs_left, right=gs_right,
                       top=gs_top, bottom=gs_bottom,
                       hspace=gs_hspace, wspace=gs_wspace)

col_info = []

# ==================== 绘制子图 ====================
for j, key in enumerate(sorted_keys):
    group = groups[key]
    col_type = group[0][1]['type']
    col_cs = None
    ax_list = []

    for i, (fp, var) in enumerate(group):
        ax = fig.add_subplot(gs[i, j], projection=ccrs.PlateCarree())
        ax.set_extent(region)
        ax_list.append(ax)

        data = pd.read_csv(fp)
        col = var['column']
        sw = pd.Series(data[col].values, index=[data['lat'], data['lon']])
        sw_2d = sw.unstack()

        if var['type'] == 'aod':
            norm = mcolors.Normalize(vmin=0, vmax=0.8)
            cmap = plt.cm.jet
            cmap.set_over('darkred')
        else:
            norm = mcolors.Normalize(vmin=-0.8, vmax=0.8)
            cmap = plt.cm.coolwarm
            cmap.set_under('darkblue')
            cmap.set_over('darkred')
        norm.clip = False

        cs = ax.pcolormesh(lon, lat, sw_2d, cmap=cmap, norm=norm, transform=ccrs.PlateCarree())
        if i == 0:
            col_cs = cs

        # 国界（请修改路径）
        shp = r'C:/Users/18203/Desktop/科研/arcgis底图/World map/World map/world_region.shp'
        try:
            ax.add_geometries(Reader(shp).geometries(), ccrs.PlateCarree(),
                              facecolor='none', edgecolor='k', linewidth=0.5)
        except:
            pass

        # 网格线
        gl = ax.gridlines(draw_labels=True, x_inline=False, y_inline=False,
                          linewidth=0.2, color='k', alpha=1, linestyle='--')
        gl.top_labels = False
        gl.right_labels = False
        if j != 0:
            gl.left_labels = False
        if i != nrows - 1:
            gl.bottom_labels = False
        gl.xlocator = mticker.FixedLocator(range(45, 105, 10))
        gl.ylocator = mticker.FixedLocator(range(25, 70, 5))
        gl.xlabel_style = {'size': 15, 'family': FONT_FAMILY, 'weight': 'bold'}
        gl.ylabel_style = {'size': 15, 'family': FONT_FAMILY, 'weight': 'bold'}
        gl.rotate_labels = False

        # 自定义标题
        title_key = os.path.basename(fp).replace('.csv', '')
        custom_title = custom_titles.get(title_key, title_key)  # 若没有匹配则显示文件名
        ax.set_title(custom_title, fontsize=FONT_SIZE+2, fontweight='bold')

    # 如果某些行该列没有数据，添加不可见的空白子图（保持网格对齐）
    for i in range(len(group), nrows):
        ax = fig.add_subplot(gs[i, j])
        ax.set_visible(False)

    col_info.append({
        'type': col_type,
        'cs': col_cs,
        'key': key,
        'ax_list': ax_list
    })

# ==================== 添加 colorbars（位置不变） ====================
aod_cs = next((info['cs'] for info in col_info if info['type'] == 'aod' and info['cs'] is not None), None)
if aod_cs:
    cbar_ax_left = fig.add_axes(cbar_left_rect)
    cb_left = fig.colorbar(aod_cs, cax=cbar_ax_left, orientation='vertical', extend='max')
    cb_left.set_label('Aerosol Optical Depth', fontsize=FONT_SIZE, fontweight='bold', rotation=90, labelpad=15)
    cb_left.ax.tick_params(labelsize=FONT_SIZE-2)
    cb_left.set_ticks(np.arange(0, 0.9, 0.1))
    cb_left.ax.yaxis.set_ticks_position(cbar_left_ticks_position)
    cb_left.ax.yaxis.set_label_position(cbar_left_ticks_position)

diff_cs = next((info['cs'] for info in col_info if info['type'] == 'diff' and info['cs'] is not None), None)
if diff_cs:
    cbar_ax_right = fig.add_axes(cbar_right_rect)
    cb_right = fig.colorbar(diff_cs, cax=cbar_ax_right, orientation='vertical', extend='both')
    cb_right.set_label('AOD Difference (MAIAC - DB)', fontsize=FONT_SIZE, fontweight='bold', rotation=90, labelpad=15)
    cb_right.ax.tick_params(labelsize=FONT_SIZE-2)
    cb_right.set_ticks(np.arange(-0.8, 0.81, 0.2))
    cb_right.ax.yaxis.set_ticks_position(cbar_right_ticks_position)
    cb_right.ax.yaxis.set_label_position(cbar_right_ticks_position)

# ==================== 保存 ====================
outfile = os.path.join(outpath, "grouped_by_first_two_letters.png")
plt.savefig(outfile, dpi=300, bbox_inches='tight')
print(f"图片已保存至: {outfile}")
plt.show()