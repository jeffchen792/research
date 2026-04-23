import matplotlib.pyplot as plt
import numpy as np

def apply_academic_style():
    """一鍵套用學術期刊級的繪圖排版"""
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = ['Arial']
    plt.rcParams['axes.labelsize'] = 16
    plt.rcParams['axes.titlesize'] = 20
    plt.rcParams['xtick.labelsize'] = 14
    plt.rcParams['ytick.labelsize'] = 14
    plt.rcParams['legend.fontsize'] = 14

# 共用物理參數
NEB_DISTANCES = np.linspace(0.0, 2.05, 15)
MIN_LEN = 15

# 各材料的獨立參數 (將原先散落在各檔案的檔名與防呆值集中)
NEB_MATERIALS = {
    "6F-HBC": {
        "file_pbe": "F_pbe_ispin_1.txt",
        "file_r2scan": "F_r2scan_ispin_1.txt",
        "file_deepmd": "F_deepmd_neb.txt",
        "file_harmonic": "F_deepmd_harmonic.txt",
        "mock_base_pbe": -443.42,
        "mock_base_r2scan": -443.20,
        "mock_base_deepmd": -453.50,
        "out_csv": "6F_HBC_Breaking.csv",
        "out_png_neb": "F_Bond_Breaking.png",
        "out_png_harmonic": "F_add_harmonic.png",
        "title_prefix": "6F-HBC"
    },
    "6Cl-HBC": {
        "file_pbe": "Cl_pbe_ispin_1.txt",
        "file_r2scan": "Cl_r2scan_ispin_1.txt",
        "file_deepmd": "Cl_deepmd_neb.txt",
        "file_harmonic": "Cl_deepmd_harmonic.txt",
        "mock_base_pbe": -480.10,   # 依據你 delta_dft 裡的設定微調
        "mock_base_r2scan": -480.20,
        "mock_base_deepmd": -480.05,
        "out_csv": "6Cl_HBC_Breaking.csv",
        "out_png_neb": "Cl_Bond_Breaking.png",
        "out_png_harmonic": "Cl_add_harmonic.png",
        "title_prefix": "6Cl-HBC"
    }
}