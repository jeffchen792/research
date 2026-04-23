import numpy as np
import pandas as pd
from ase.io import iread
from ase.neighborlist import neighbor_list
import os

# ==========================================
# 1. 第一線廠房設定區 (Local Settings)
# ==========================================
MAT_KEY = "6Cl-HBC"  
halo_type = "Cl"     
FILE_NAME = f"{halo_type}_GCMC_Evolution.cfg"

NA_TYPE = 4          # 鈉原子的 Type ID

# --- 👑 團簇判定演算法核心參數 ---
DCUT_NA_NA = 3.1     # Na-Na 截斷半徑 rc (請根據你的 RDF 第一波谷微調)
CLUSTER_MIN = 5      # 系統拓樸閾值：相連的 Na 數量 >= 3 判定為 3D 團簇 (排除 Dimer)
# ==========================================

def detect_na_cluster_formation():
    """
    團簇偵測探測器：掃描軌跡檔，利用圖論 (Graph Theory) 找出 Na 原子連線網絡。
    一旦最大連通分量 (Connected Component) 大於等於設定閾值，立即回報並中斷。
    """
    print("\n" + "="*60)
    print(f"🚀 [團簇警報系統] 啟動 - 當前監控材料: {MAT_KEY}")
    print(f"⚙️ 判定標準: Na-Na 距離 <= {DCUT_NA_NA} Å 且 聚集數量 >= {CLUSTER_MIN}")
    print("="*60)
    
    if not os.path.exists(FILE_NAME):
        print(f"❌ 錯誤: 找不到軌跡檔 '{FILE_NAME}'。")
        return

    cluster_found_frame = -1
    max_size_at_trigger = 0

    print(f"⏳ 正在逐幀掃描 {FILE_NAME} ...\n")
    
    for frame_idx, atoms in enumerate(iread(FILE_NAME)):
        
        if 'type' in atoms.arrays:
            types = atoms.get_array('type')
        else:
            types = atoms.numbers

        # 1. 取得空間中所有的原子配對 (ij)
        i_list, j_list = neighbor_list('ij', atoms, DCUT_NA_NA)
        
        # 2. 建立 Na-Na 的相鄰矩陣 (Adjacency List)
        na_adj = {}
        for idx in range(len(i_list)):
            i, j = i_list[idx], j_list[idx]
            # 確保 i, j 都是 Na 原子
            if types[i] == NA_TYPE and types[j] == NA_TYPE:
                na_adj.setdefault(i, []).append(j)
                
        # 3. 執行圖論尋訪 (DFS)，計算最大連通網路大小
        visited = set()
        current_max_cluster = 0
        
        for node in na_adj.keys():
            if node not in visited:
                stack = [node]
                cluster_size = 0
                while stack:
                    curr = stack.pop()
                    if curr not in visited:
                        visited.add(curr)
                        cluster_size += 1
                        # 將鄰居加入 stack 繼續尋訪
                        stack.extend(na_adj.get(curr, []))
                
                if cluster_size > current_max_cluster:
                    current_max_cluster = cluster_size

        # 4. 即時監測與閾值判定
        if frame_idx % 50 == 0:
             print(f"🔍 掃描至第 {frame_idx} 幀... 當前最大 Na 聚集數: {current_max_cluster}")

        if current_max_cluster >= CLUSTER_MIN:
            cluster_found_frame = frame_idx
            max_size_at_trigger = current_max_cluster
            break # 抓到臨界點，立刻切斷迴圈！

    print("\n" + "="*60)
    if cluster_found_frame != -1:
        print(f"🚨🚨 [警告] 偵測到金屬團簇形成！ 🚨🚨")
        print(f"📍 觸發位置: 第 {cluster_found_frame} 幀 (Frame)")
        print(f"📦 團簇規模: {max_size_at_trigger} 個 Na 原子相連")
        print("💡 建議後續動作: 前往該幀提取化學勢 (μ) 與總容量數據，繪製臨界點。")
    else:
        print(f"✅ 掃描完成。在全部軌跡中，未發現大於等於 {CLUSTER_MIN} 顆的 Na 團簇。")
        print("💡 結論: 該 GCMC 模擬區間內，吸附機制仍以單層/分散吸附為主。")
    print("="*60)

if __name__ == "__main__":
    detect_na_cluster_formation()