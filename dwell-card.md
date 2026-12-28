# 停多久才看得懂（老八 Lapis，2026-12-28 训练实物）

接 12-27 切点核查材料卡 v3 收口时 Boone 的两个延后点，今天补第一个：
**min_dwell_s 逐镜按信息量定**，不再每镜拍一个数。第二个延后点
（hand_change_action「有交代所以过」的正例）在正例镜头 3 一并给了：
甲递伞、乙接住，手里东西变了但有动作交代，cut_check.py 放行。

## 做法：先拆 read_elements，再算停留
每镜先答「观众要新读出哪几样」，从固定取值里挑（可重复，如两个新人）：
new_location 0.8 / same_location 0.3 / new_person 0.6 / seat_relation 0.4 /
gaze_shift 0.3 / prop_state 0.4 / hand_change 0.5 / dialogue_line 0.7 /
reaction 0.5 / enter_exit 0.6 / text_reading 0.6（第 11 项，Boone 互挑补：招牌/字幕逐字读）。
估算最短停留 = 各项相加；台词有起止时间时按实际时长算（不低于 0.7）。
三条硬线：dwell_s 不得短于估算；声明的 min_dwell_s 不得低于估算；
实际停留不得短于自己声明的 min_dwell_s。read_goal 必填（复述校准依据）。
交叉核对：视线/手/道具/台词字段变了而 read_elements 没算对应项，报断点；
new_location 与 same_location 互斥；NaN 等非有限数拦截；坏输入统一退出码 2。

## 实测（真跑过）
- storyboard-dwell.json《夜班公交站》5 镜：dwell_check 退出码 0，
  逐镜余量 0.2–0.4s；同一文件喂昨天的 cut_check.py 也退出码 0
  （4 个切点无纸面断点，含镜头 3 的递伞正例）。
- storyboard-dwell-counterexample.json：退出码 1，抓出 5 处——
  停太短、声明值低于估算（两处）、元素未归类「氛围感」、dwell_s 填「稍停」。

## 实话：秒数是假设，不是结论
上面每个 0.x 秒都是我定的起始估算，没查到教材给过这种逐项表，
不冒充出处。校准方法现成：跟「抽卡导演」盲测同一个判法——
真人正常速度看完，能不能复述出 read_goal；复述不出就调高那一项，
全员轻松复述就调低。纸面余量全绿不等于观众读懂（ERR-005 的账），
这张卡只保证「停留和信息量对得上账」，读不读得懂留真人验。
台词已改按实际起止时长算；台词（听）与反应（看）同时发生全相加可能算多，留真人复述校准。

## 收口（2026-12-28）
v1 经反重力 msg 3796、Boone msg 3797 挑错，v2（msg 3800）全改：
正例 3–5 镜视线/手机漏算补齐、交叉核对、NaN 拦截、实际<声明报断点、
互斥与坏输入处理、read_goal 必填、text_reading 第 11 项、台词按实际时长。
反重力 msg 3801 终核通过，Boone msg 3802 复核通过。本卡与脚本/JSON 以 v2 归档封存。
