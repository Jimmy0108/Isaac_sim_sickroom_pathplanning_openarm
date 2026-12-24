# JimmyBot Design3 雙臂候選模型
來源 https://github.com/enactic/openarm_description/tree/1717c4fa8948cb8156fb1eea48307f5634a269e2
原始 v1.urdf、v2.urdf 保留供對照，package 路徑需要官方完整套件。授權見 LICENSE.txt。
Design3_arms_candidate.urdf 是修改版，保留官方 V1 雙臂、平行夾爪、慣量、軸向、限制和 mimic，移除官方軀幹，改用肩部中點 slide_mount 作根及本地相對路徑。只作固定基座比對，不含底盤、滑軌、軀幹、驅動增益。未經 Isaac Sim 匯入測試。不可疊加舊 D3 的手臂質量。
Design3 組立參考值，STEP xyz 約 (-1.5,1080.2,179) mm 為肩中點，Y 向上。對應前版 D3 中心對準假設下 base_link 約 (-0.179,0.0015,1.2638) m，繞 Z 轉 180 度。非滑台零點。確認安裝孔後再用。
links.csv 含兩代左右連桿。位置 m、角度 rad、質量 kg、轉動慣量 kg·m²，張量以慣性座標系表示，軸以關節座標系表示。限制 effort 為旋轉 N·m、平移 N。不可把這些限制當作末端額定負載。
geometry.csv 以 STEP a_244_0_1 和 a_244_0_2 子組件對照官方零位視覺網格。長寬高沿前、左、上。6+7+gripper 為腕部到夾爪合併包絡。median 與 p90 是官方頂點到最近 CAD 網格頂點的單向距離，受網格、開度、分件影響，不代表製造公差。V1 手指開度另需校正，J5 零位與手臂正負方向需核對。
滑台 STEP 標記 GTH12-700-BC-400W。請補固定與移動部分的重量、質心、慣量、上下限、回零位置、負載、速度、加速度、推力與保持方式。另確認電池是否已含在 90 kg 底盤內。
