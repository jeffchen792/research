# settings.py
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
# --- 圖片出貨規格 ---
PLOT_CONFIG = {
    "format": "png",       # 可隨時改為 'svg' 或 'pdf'
    "dpi": 300,            # 輸出解析度
    "figsize": (8, 6),     # 標準畫布大小
    "bbox_inches": "tight" # 確保圖片邊緣不會被裁切
}
def apply_academic_style():
    """呼叫此函數，一鍵套用學術期刊級的繪圖排版"""
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = ['Arial']
    # 你甚至可以把常用的字體大小統一寫在這裡
    plt.rcParams['axes.labelsize'] = 14
    plt.rcParams['axes.titlesize'] = 16
    plt.rcParams['xtick.labelsize'] = 12
    plt.rcParams['ytick.labelsize'] = 12
# 共通參數
E_BULK_NA = -1.55848169344534

# 各材料的獨立參數
MATERIALS = {
    "6F-HBC": {
        "filename": "F_all_gcmc_data.txt",
        "V0": 17326.318 ,
        "A0": 1327.93,
        "Z0": 13.0474737119337,
        "E_HOST": -14603.386  ,
        "color_cap": "#2ca02c",
        "color_eng": "#1f77b4",
        "color_strain": "#d62728" # 可以順便把專屬配色寫進來
    },
    "6Cl-HBC": {
        "filename": "Cl_all_gcmc_data.txt",
        "V0":  21059.522 ,
        "A0": 1593.50369,
        "Z0": 13.2158842160994,
        "E_HOST": -14279.877   ,
        "color_cap": "#2ca02c", 
        "color_eng": "#1f77b4",
        "color_strain": "#d62728"
    }
}