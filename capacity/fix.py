# fix_capacity.py

input_file = 'Cl_all_gcmc_data.txt'
output_file = 'Cl_all_gcmc_data_fixed.txt'

# 設定質量與轉換比例
wrong_mass = 20177.472
correct_mass = 23336.83
correction_ratio = wrong_mass / correct_mass

with open(input_file, 'r') as fin, open(output_file, 'w') as fout:
    for line in fin:
        parts = line.strip().split()
        
        # 檢查該行是否為數據行：欄位夠多，且開頭是數字 (迴圈的 Step)
        if len(parts) >= 5 and parts[0].isdigit():
            # CAPACITY 位於第 4 個欄位 (索引值為 3)
            old_capacity = float(parts[3])
            
            # 套用比例修正
            new_capacity = old_capacity * correction_ratio
            
            # 將新的 capacity 轉成字串並替換回去 (保留小數點精度)
            parts[3] = f"{new_capacity:.15f}"
            
            # 重新組裝該行並寫入新檔案
            fout.write('\t'.join(parts) + '\n')
        else:
            # 如果是標題行 (如 Loop, N_STEP...) 或空行，直接原封不動寫入
            fout.write(line)

print("🎉 資料修復完成！請查看 Cl_all_gcmc_data_fixed.txt")