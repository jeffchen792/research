import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from ase.io import iread
from ase.neighborlist import neighbor_list
import os
import csv

# ==========================================
# 📞 引入總公司標準規範 (Import from settings.py)
# ==========================================
from settings import PLOT_CONFIG, apply_academic_style, MATERIALS

# ==========================================
# 1. 第一線廠房設定區 (Local Settings)
# ==========================================

halo_type = "F"     # 用於尋找對應的軌跡檔前綴
MAT_KEY = f"6{halo_type}-HBC"   # 對應 settings.py 內 MATERIALS 的鍵值
FILE_NAME = f"{halo_type}_GCMC_Evolution.cfg" 
OUTPUT_CSV = f"{MAT_KEY}_capacity_results_CN.csv"  
# 副檔名自動跟隨總公司的 PLOT_CONFIG 設定
OUTPUT_PLOT = f"{MAT_KEY}_capacity_trends.{PLOT_CONFIG['format']}" 

C_TYPE = 1                         
HALOGEN_TYPE = 3                   
H_TYPE = 2                         
NA_TYPE = 4                        

# --- 判定演算法參數 ---
DCUT_NA_C = 3.35      
CN_THRESHOLD = 11     
# ==========================================

def plot_capacity_trends(csv_file, img_file, mat_key):
    """圖表視覺化部門：套用 settings.py 規範繪製折線圖"""
    print("\n" + "="*60)
    print(f"🎨 正在進入繪圖部門，套用總公司學術期刊級排版...")
    
    if not os.path.exists(csv_file):
        print(f"❌ 繪圖失敗：找不到 CSV 檔案 '{csv_file}'")
        return
        
    df = pd.read_csv(csv_file)
    
    # 1. 套用總公司字體與排版規範
    apply_academic_style()
    
    # 2. 建立標準畫布 (從 settings 讀取尺寸)
    plt.figure(figsize=PLOT_CONFIG["figsize"])
    
    # 3. 取得該材料的專屬配色
    mat_colors = MATERIALS.get(mat_key, {})
    # 預設防呆機制：如果 settings 裡沒寫顏色，就用預設色
    color_cap = mat_colors.get("color_cap", "#2ca02c") 
    color_eng = mat_colors.get("color_eng", "#1f77b4")
    color_strain = mat_colors.get("color_strain", "#d62728")
    
    # 4. 繪製曲線 (顏色套用 MATERIALS 設定)
    plt.plot(df['Frame'], df['Cap_Interlayer_mAh_g'], 
             label=f'Interlayer ', color=color_eng, linewidth=1)
    plt.plot(df['Frame'], df['Cap_Edge_mAh_g'], 
             label=f'Edge ', color=color_strain, linewidth=1)
    plt.plot(df['Frame'], df['Cap_Total_mAh_g'], 
             label='Total Capacity', color=color_cap, linestyle='--', linewidth=1, alpha=0.8)
    
    # 5. 裝飾圖表
    plt.xlabel('Loop', fontweight ='bold')
    plt.ylabel('Capacity (mAh/g)',fontweight ='bold')
    #plt.title(f'[{mat_key}] Na Storage Mechanism Evolution')
    plt.legend(loc='best')
    plt.grid(True, linestyle=':', alpha=0.7)
    
    # 6. 依照總公司規格封裝出貨 (dpi 與 bbox_inches)
    plt.savefig(img_file, 
                dpi=PLOT_CONFIG["dpi"], 
                bbox_inches=PLOT_CONFIG["bbox_inches"])
    plt.close() 
    
    print(f"✅ 繪圖完成！折線圖已成功儲存至: {img_file}")
    print("="*60)


def analyze_trajectory_to_csv():
    print("="*60)
    print(f"🚀 GCMC 儲鈉機制高通量分析工廠 - 當前目標: {MAT_KEY}")
    print("="*60)
    
    if not os.path.exists(FILE_NAME):
        print(f"❌ 錯誤: 找不到檔案 '{FILE_NAME}'。")
        return
        
    print(f"⏳ 正在準備開啟 {FILE_NAME} 並建立 CSV 報表 ({OUTPUT_CSV})...")
    
    with open(OUTPUT_CSV, mode='w', newline='') as csv_file:
        writer = csv.writer(csv_file)
        
        header = ['Frame', 'Total_Na', 'Interlayer_Na', 'Edge_Na', 
                  'Cap_Interlayer_mAh_g', 'Cap_Edge_mAh_g', 'Cap_Total_mAh_g']
        writer.writerow(header)
        
        frame_idx = 0 
        for frame_idx, atoms in enumerate(iread(FILE_NAME)):
            
            if frame_idx % 50 == 0:
                print(f"⚙️ 正在處理第 {frame_idx} 幀...")

            if 'type' in atoms.arrays:
                types = atoms.get_array('type')
            else:
                types = atoms.numbers

            na_c_counts = {idx: 0 for idx, t in enumerate(types) if t == NA_TYPE}
            i_list, j_list = neighbor_list('ij', atoms, DCUT_NA_C)
            
            for i_idx, j_idx in zip(i_list, j_list):
                if types[i_idx] == NA_TYPE and types[j_idx] == C_TYPE:
                    na_c_counts[i_idx] += 1
                    
            n_interlayer = 0
            n_edge = 0
            
            for idx, atom_type in enumerate(types):
                if atom_type == NA_TYPE:
                    c_neighbors = na_c_counts.get(idx, 0)
                    if c_neighbors < CN_THRESHOLD:
                        n_edge += 1
                    else:
                        n_interlayer += 1

            n_carbon = np.sum(types == C_TYPE)
            if n_carbon == 0:
                cap_interlayer, cap_edge, cap_total = 0.0, 0.0, 0.0
            else:
                # ⚠️ 修正區：根據不同的材料系統，直接賦予正確的理論總質量
                # 這裡不再依賴計算碳原子數量，而是直接寫死該材料的 32 片系統總質量
                if MAT_KEY == "6Cl-HBC":
                    total_mass = 23336.832
                elif MAT_KEY == "6F-HBC":
                    total_mass = 20177.472
                else:
                    # 預防萬一，如果遇到未知的材料，才退回原本的純碳計算方式，並給出警告
                    print(f"⚠️ 警告：未設定 {MAT_KEY} 的總質量，將退回使用純碳質量計算！")
                    total_mass = n_carbon * 12.011 
                
                faraday_constant_mah = 26801 
                
                cap_interlayer = (n_interlayer * faraday_constant_mah) / total_mass
                cap_edge = (n_edge * faraday_constant_mah) / total_mass
                cap_total = cap_interlayer + cap_edge
                

            
            row_data = [
                frame_idx,
                n_interlayer + n_edge,
                n_interlayer,
                n_edge,
                round(cap_interlayer, 2),
                round(cap_edge, 2),
                round(cap_total, 2)
            ]
            writer.writerow(row_data)
            
    print("\n" + "="*60)
    print(f"✅ 運算處理完成！共分析了 {frame_idx + 1 if 'frame_idx' in locals() else 0} 幀軌跡。")
    print(f"📁 數據已成功儲存至: {OUTPUT_CSV}")
    
    # 運算結束後，直接將 MAT_KEY 傳入繪圖部門
    plot_capacity_trends(OUTPUT_CSV, OUTPUT_PLOT, MAT_KEY)


if __name__ == "__main__":
    analyze_trajectory_to_csv()