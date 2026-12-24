# JimmyBot D4.1｜Design3 病房與急煞研究副本

1. 把 JimmyBot_D41.zip 放在 /workspace/，停止時間軸、儲存現有場景。在 Script Editor 貼上 Open_JimmyBot_D41.py 全文，Ctrl+Enter。若目錄已存在會沿用，更新時先另存舊資料夾。切換模式先重啟 Isaac Sim。
2. BRAKE 自動開 OpenArm_Brake.usda 和面板，保持停止。第一次用 Down、左右 0 kg、下降 0，按 RUN / Play。試驗時只使用原地板，暫時停用病房障礙物。AUTO 8 固定當前姿勢和滑台設定，強制空載，前後各跑 B0–B3。Forward 前舉與 Side 側舉要分開選。姿勢為試驗初態，沒有升降或抬臂過程。負載單跑以手部局部 Z +95 mm 的虛擬質量近似。輸入上限並非額定承重。若 ARM_NOT_HELD，先核對力矩與負載。
3. D4_data 依 session 分組，檢查 summary.json、samples.csv、stability.csv、jerk.csv 與各次量測輸出。沿用欄名 head 指滑台，肩部取 link0，palm 取 hand 原點。COM、ZMP、jerk 是模擬估計。機械功不等於耗電。
4. WARD 開完整 OpenArm_Ward.usda 做稽核。NAV 使用同一場景與 navigation，兩端放相同的 ward_relay.key（未附），確認主機位址與 ROS Bridge，建立圖後 Play，在 T35 的 navigation 執行 python3 t35_start.py。只適用預設 Down、零下降、空載。煞車面板調整不會回寫病房。先驗收方向、停車、雷達盲區與轉彎淨空。導航上限 0.18 m/s。禁用外伸姿勢導航直到更新外框與高處避障。

## 設定與限制
面板可改下降距離、移動座與固定柱質量、推力、剛性、阻尼。lift.json 可改預設值、速度、行程、質心、尺寸、電子設備、手臂增益和姿勢。單位 m、kg、s、N，poses_deg 為度。rail_com 和 electronics_com 相對 base_link，slide_com 相對 slide_mount。預設底盤 90 kg 加固定柱 6 kg、電裝 14 kg，輪組另計。移動座 3 kg 和雙臂約 12.177 kg 分開計。待確認電池是否重計。推力 600 N、速度 0.08 m/s、剛性 250000 N/m、阻尼 3500 N·s/m 均為試值。下降從 CAD 原位起算，95 mm 是測試限制。固定架與滑台慣量採等效方盒。請以銘牌、BOM、行程、原點、加減速和保持煞車資料校準。

## 比對與驗證
官方文件 https://docs.openarm.dev/api-reference/description/
來源與差異見 reference/README.md、原始 v1.urdf 和 v2.urdf、根目錄 LICENSE.txt、geometry.csv 和 links.csv。Design3_arms_candidate.urdf 的 22 組慣性資料、18 個活動軸及限制均與 V1 原始 URDF 逐欄一致。兩肩安裝變換改為 Design3。USD 旋轉限位換算成度，慣量按主軸表示。USD 手指用相同目標分別驅動，未做機械 mimic，未建立獨立 TCP 剛體。腕爪分件與滑台歸屬依幾何推定，詳 parts.csv。碰撞用簡化盒，不能以本模型排除干涉。原位外觀核對為 STEP 三角網格的位置，不含 CAD 材質與加工公差。
CPU_tests.csv 為獨立 ovphysx CPU 測試，180 Hz，0.9 m/s，空載，直接寫驅動輪速度目標。僅驗證模型及控制計算能執行，不代表 Isaac Sim Kit、六輪接觸記錄、導航或實車驗收。每組一次，不作統計結論。
