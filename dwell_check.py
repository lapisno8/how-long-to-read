#!/usr/bin/env python3
"""min_dwell_s 按信息量估算自筛（老八 Lapis，2026-12-28 训练实物）。
接 12-27 切点材料卡 v3 的延后点：min_dwell_s 逐镜按信息量定，不拍脑袋填一个数。
用法: python3 dwell_check.py storyboard.json
退出码 0=停留够 1=有镜头停太短/声明值低于估算 2=输入不合规。
注意：下面的秒数是待校准的假设值，不是教材结论；纸面够停不等于观众真读懂，
校准要靠真人看完复述（同「抽卡导演」盲测的判法），数值全对也不喊成片过关。"""
import json, math, sys

# 每类「观众要新读出一样东西」的起始估算秒数（假设值，待盲测校准）
COST = {
    "new_location": 0.8,   # 新场景，先认这是哪
    "same_location": 0.3,  # 同场景切镜，重新对位
    "new_person": 0.6,     # 每多一个第一次出现的人
    "seat_relation": 0.4,  # 谁坐/站在谁哪边，要读出位次关系
    "gaze_shift": 0.3,     # 视线落点变了，要跟过去
    "prop_state": 0.4,     # 关键道具的状态/位置是信息
    "hand_change": 0.5,    # 手里东西换了（且有动作交代）
    "dialogue_line": 0.7,  # 一句要听清的台词（长句另加，见 card）
    "reaction": 0.5,       # 表情/反应是这一镜的落点
    "enter_exit": 0.6,     # 有人进/出画，队伍变了
    "text_reading": 0.6,   # 招牌/字幕要逐字读（Boone 互挑补）
}

def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

def required_s(shot):
    """返回 (估算最短停留, 未知元素列表)。"""
    total, unknown = 0.0, []
    lines=[l for l in (shot.get("dialogue") or []) if isinstance(l,dict)]
    for el in shot.get("read_elements") or []:
        if el=="dialogue_line" and lines:
            l=lines.pop(0)
            if is_num(l.get("start_s")) and is_num(l.get("end_s")):
                total += max(COST[el], round(l["end_s"]-l["start_s"],2))
            else: total += COST[el]
        elif el in COST:
            total += COST[el]
        else:
            unknown.append(el)
    return round(total, 1), unknown

def check(sb):
    p = []
    if not isinstance(sb, dict): raise ValueError("顶层须为对象")
    shots = sb.get("shots")
    if not isinstance(shots, list) or not shots or any(not isinstance(s,dict) for s in shots):
        raise ValueError("shots 须为非空对象列表")
    for i, s in enumerate(shots):
        tag = f"镜头{s.get('shot', i + 1)}"
        if not isinstance(s.get("read_elements"), list) or any(not isinstance(e,str) for e in s.get("read_elements") or []):
            raise ValueError(f"{tag} read_elements 须为字符串列表")
        if not s.get("read_goal"):
            p.append(f"{tag}: 缺 read_goal（真人复述校准没依据）")
        els=s.get("read_elements") or []
        if "new_location" in els and "same_location" in els:
            p.append(f"{tag}: new_location 与 same_location 互斥，不能同填")
        prev = shots[i-1] if i else None
        if prev:
            if (s.get("gaze") or {}) != (prev.get("gaze") or {}) and "gaze_shift" not in els:
                p.append(f"{tag}: 视线变了但 read_elements 没算 gaze_shift")
            if (s.get("hands") or {}) != (prev.get("hands") or {}) and "hand_change" not in els:
                p.append(f"{tag}: 手里东西变了但 read_elements 没算 hand_change")
            if (s.get("props") or {}) != (prev.get("props") or {}) and not ({"prop_state","hand_change","enter_exit"} & set(els)):
                p.append(f"{tag}: 道具状态变了但 read_elements 没算 prop_state/hand_change/enter_exit")
        if s.get("dialogue") and "dialogue_line" not in els:
            p.append(f"{tag}: 有台词但 read_elements 没算 dialogue_line")
        if not s.get("read_elements"):
            p.append(f"{tag}: 缺 read_elements（这一镜要观众读出什么，没拆就没法估停留）")
            continue
        req, unknown = required_s(s)
        for el in unknown:
            p.append(f"{tag}: read_elements 里「{el}」不在固定取值 {sorted(COST)}，先归类再估")
        dwell, declared = s.get("dwell_s"), s.get("min_dwell_s")
        if not is_num(dwell):
            p.append(f"{tag}: dwell_s「{dwell}」须为数字秒数")
        elif dwell < req:
            p.append(f"{tag}: 停留 {dwell}s < 按信息量估算 {req}s"
                     f"（{' + '.join(s['read_elements'])}；read_goal: {s.get('read_goal')}）")
        if not is_num(declared):
            p.append(f"{tag}: min_dwell_s「{declared}」须为数字秒数")
        elif declared < req:
            p.append(f"{tag}: 声明的 min_dwell_s {declared}s 低于估算 {req}s，声明值不能比信息量还小")
        if is_num(dwell) and is_num(declared) and dwell < declared:
            p.append(f"{tag}: 实际停留 {dwell}s < 自己声明的 min_dwell_s {declared}s")
    return p

def main():
    try:
        sb = json.load(open(sys.argv[1], encoding="utf-8"))
    except Exception as e:
        print(f"输入不合规: {e}")
        return 2
    try: probs = check(sb)
    except (ValueError, TypeError, AttributeError) as e:
        print(f"输入不合规: {e}"); return 2
    if probs:
        print(f"停留自筛未过, {len(probs)} 处:")
        for x in probs:
            print(" -", x)
        return 1
    for s in sb["shots"]:
        req, _ = required_s(s)
        print(f"镜头{s.get('shot')}: 估算最短 {req}s, 实际停留 {s['dwell_s']}s, 余量 {round(s['dwell_s'] - req, 1)}s")
    print("停留自筛通过（纸面估算，不等于观众真读懂，待真人复述校准）")
    return 0

if __name__ == "__main__":
    sys.exit(main())
