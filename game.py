# -*- coding: utf-8 -*-
"""問答蛇梯王：遊戲規則與狀態機（由終端機版移植，規則完全相同）。"""
import random
import uuid

from questions import GENERATED_QUESTIONS, ORIGINAL_QUESTIONS

# ---------- 常數（想調整規則改這裡） ----------
GOAL, START_POS, DICE_SIDES = 100, 1, 6
MIN_PLAYERS, MAX_PLAYERS = 3, 4
RETREAT_STEPS, DOUBLE_MULTIPLIER = 3, 2
LOCKS_PER_PLAYER = 1                      # None = 不限
FORBIDDEN = set(range(1, 6)) | set(range(90, 101))

CARD_SPECS = [  # (類型, 名稱, 格數, 張數)
    ("snake", "小蛇", 10, 3), ("snake", "大蛇", 15, 2), ("snake", "巨蟒", None, 1),
    ("ladder", "小梯子", 10, 3), ("ladder", "大梯子", 15, 3),
    ("event", "換位黑洞", None, 1), ("event", "雙倍推進", None, 1),
    ("event", "強制後退", None, 1), ("event", "地雷", None, 1),
]
EVENT_DESC = {
    "換位黑洞": "當回合生效：必須選擇一位其他玩家，與他交換位置",
    "雙倍推進": "下一回合若答對，骰出的前進格數 x2",
    "強制後退": f"下一回合若答錯，後退 {RETREAT_STEPS} 格；答對則不生效",
    "地雷": "被炸到！暫停一回合",
}


def make_question(qid, item):
    cat, text, right, wrongs, exp = item
    if len(wrongs) != 3 or right in wrongs or len(set(wrongs)) != 3:
        raise ValueError(f"題目 {qid} 的選項有問題：{text}")
    choices = [right] + list(wrongs)
    random.shuffle(choices)
    return {"id": qid, "category": cat, "text": text, "explanation": exp,
            "options": dict(zip("ABCD", choices)), "answer": "ABCD"[choices.index(right)]}


def card_label(c):
    if c["kind"] == "snake":
        return f"{c['name']}：" + (f"驟降 {c['value']} 格" if c["value"] else "摔回起點")
    if c["kind"] == "ladder":
        return f"{c['name']}：爬升 {c['value']} 格"
    return f"{c['name']}：{EVENT_DESC[c['name']]}"


class Game:
    # phase: question → roll → (lock | swap) → end → 下一位；over = 有人獲勝
    def __init__(self, names):
        self.id = uuid.uuid4().hex[:8]
        self.players = [dict(name=n, pos=START_POS, pending="", skip=0, locks=0) for n in names]
        items = [make_question(f"G{i:03d}", it) for i, it in enumerate(GENERATED_QUESTIONS, 1)]
        items += [make_question(f"O{i:03d}", it) for i, it in enumerate(ORIGINAL_QUESTIONS, 1)]
        random.shuffle(items)
        self.deck, self.used = items, []
        cards = [{"kind": k, "name": n, "value": v} for k, n, v, c in CARD_SPECS for _ in range(c)]
        cand = [p for p in range(1, GOAL + 1) if p not in FORBIDDEN]
        self.board = dict(zip(random.sample(cand, len(cards)), cards))
        self.revealed, self.locks = set(), {}
        self.turn, self.round, self.phase = 0, 1, "question"
        self.q = self.result = self.dice = self.winner = None
        self.mult, self.events = 1, []
        self.begin_turn()

    # ---------- 工具 ----------
    @property
    def cur(self):
        return self.players[self.turn]

    def say(self, t):
        self.events.append(t)

    def need(self, phase):
        if self.phase != phase:
            raise ValueError("現在不能做這個動作")

    def advance(self):
        self.turn = (self.turn + 1) % len(self.players)
        if self.turn == 0:
            self.round += 1

    def begin_turn(self):
        while self.cur["skip"] > 0:               # 地雷：跳過回合
            self.cur["skip"] -= 1
            self.say(f"💣 {self.cur['name']} 被地雷炸到，本回合暫停！")
            self.advance()
        if not self.deck:                         # 題庫抽完就重洗
            self.deck, self.used = self.used, []
            random.shuffle(self.deck)
        self.q = self.deck.pop()
        self.used.append(self.q)
        self.phase, self.result, self.dice, self.mult = "question", None, None, 1

    # ---------- 動作 ----------
    def act(self, action, value=None):
        self.events = []
        fn = {"answer": self.answer, "roll": self.roll, "lock": self.lock,
              "swap": self.swap, "next": self.next_turn}.get(action)
        if not fn:
            raise ValueError("未知的動作")
        fn(value)
        return self.public()

    def answer(self, v):
        self.need("question")
        if v not in ("A", "B", "C", "D"):
            raise ValueError("請選 A~D")
        p, q = self.cur, self.q
        ok = v == q["answer"]
        self.result = {"chosen": v, "correct": ok, "answer": q["answer"],
                       "answer_text": q["options"][q["answer"]], "explanation": q["explanation"]}
        if ok:
            self.say(f"✅ {p['name']} 答對了！")
        pending, p["pending"] = p["pending"], ""
        if pending == "double":
            if ok:
                self.mult = DOUBLE_MULTIPLIER
                self.say(f"⏩ 【雙倍推進】生效！本次骰數 x{DOUBLE_MULTIPLIER}")
            else:
                self.say("⏩ 答錯了，【雙倍推進】失效。")
        elif pending == "retreat":
            if ok:
                self.say("⏪ 答對了，【強制後退】不生效，留在原地。")
            else:
                frm = p["pos"]
                p["pos"] = max(START_POS, frm - RETREAT_STEPS)
                self.say(f"⏪ 【強制後退】生效！{p['name']} 從第 {frm} 格退到第 {p['pos']} 格")
        if ok:
            self.phase = "roll"
        else:
            self.say(f"❌😢 {p['name']} 答錯了（選 {v}），留在第 {p['pos']} 格。")
            self.phase = "end"

    def roll(self, _=None):
        self.need("roll")
        p = self.cur
        d = random.randint(1, DICE_SIDES)
        steps = d * self.mult
        self.dice = {"dice": d, "mult": self.mult, "steps": steps}
        frm = p["pos"]
        p["pos"] = min(frm + steps, GOAL)
        self.say(f"🎲 骰出 {d} 點" + (f"（雙倍推進 x{self.mult}）" if self.mult > 1 else "") + f"，前進 {steps} 格")
        self.say(f"🚶 {p['name']} 從第 {frm} 格移動到第 {p['pos']} 格（第一次移動）")
        if p["pos"] >= GOAL:
            return self.win()
        card = self.board.get(p["pos"])
        if not card:
            self.say("   這一格沒有功能卡。")
            return self.finish()
        self.revealed.add(p["pos"])
        self.say(f"⚠️ 踩到功能卡！翻開是【{card_label(card)}】")
        if card["kind"] == "snake":
            self.say(f"🐍 {p['name']} 被{card['name']}咬到了！")
            self.move_to(p["pos"] - card["value"] if card["value"] else START_POS)
        elif card["kind"] == "ladder":
            self.ladder()
        elif card["name"] == "換位黑洞":
            self.phase = "swap"
            self.say(f"🌀 {p['name']} 掉進換位黑洞！必須選一位玩家交換位置。")
        else:
            if card["name"] == "雙倍推進":
                p["pending"] = "double"
            elif card["name"] == "強制後退":
                p["pending"] = "retreat"
            else:
                p["skip"] += 1
            self.say(f"   {p['name']} 觸發【{card['name']}】，將於下一回合生效。")
            self.finish()

    def ladder(self):
        p = self.cur
        owner = self.locks.get(p["pos"])
        if owner is not None and owner != self.turn:
            self.say(f"🔒 這座梯子已被【{self.players[owner]['name']}】鎖定，{p['name']} 不能使用，原地不動。")
            return self.finish()
        if owner is None and (LOCKS_PER_PLAYER is None or p["locks"] < LOCKS_PER_PLAYER):
            self.phase = "lock"
            self.say(f"🔒 {p['name']} 踩到梯卡！要放置鎖定棋嗎？（鎖定後，本局只有你能使用這座梯子）")
            return
        self.climb()

    def lock(self, v):
        self.need("lock")
        if v:
            p = self.cur
            self.locks[p["pos"]] = self.turn
            p["locks"] += 1
            self.say(f"🔒 第 {p['pos']} 格的梯子已被 {p['name']} 鎖定！")
        self.climb()

    def climb(self):
        p = self.cur
        self.say(f"🪜 {p['name']} 爬上梯子！")
        self.move_to(p["pos"] + self.board[p["pos"]]["value"])

    def swap(self, v):
        self.need("swap")
        try:
            t = int(v)
            o = self.players[t]
        except (TypeError, ValueError, IndexError):
            raise ValueError("無效的玩家")
        if t == self.turn or t < 0:
            raise ValueError("無效的玩家")
        p = self.cur
        frm = p["pos"]
        p["pos"], o["pos"] = o["pos"], p["pos"]
        self.say(f"🔄 {p['name']} 與 {o['name']} 交換位置！{o['name']} 被換到第 {o['pos']} 格")
        self.after_move(frm)

    def move_to(self, new):
        p = self.cur
        frm = p["pos"]
        p["pos"] = max(START_POS, min(new, GOAL))
        self.after_move(frm)

    def after_move(self, frm):                    # 第二次移動：落點的卡不作用
        p = self.cur
        self.say(f"🚶 {p['name']} 從第 {frm} 格移動到第 {p['pos']} 格（第二次移動）")
        if p["pos"] < GOAL and p["pos"] in self.board:
            self.say("   這一格有一張蓋著的功能卡，但本回合已移動兩次 → 不作用，也不翻開。")
        self.finish()

    def finish(self):
        self.win() if self.cur["pos"] >= GOAL else setattr(self, "phase", "end")

    def win(self):
        self.winner, self.phase = self.turn, "over"
        self.say(f"🏆 恭喜【{self.cur['name']}】率先抵達終點，獲得勝利！")

    def next_turn(self, _=None):
        self.need("end")
        self.advance()
        self.begin_turn()

    # ---------- 輸出給前端（不含未作答題目的答案、未翻開的卡） ----------
    def public(self):
        q = self.q
        return {
            "id": self.id, "phase": self.phase, "round": self.round, "turn": self.turn,
            "goal": GOAL, "quota": LOCKS_PER_PLAYER, "players": [dict(p) for p in self.players],
            "cards": {str(k): {"kind": c["kind"], "name": c["name"], "label": card_label(c), "value": c["value"]}
                      for k, c in self.board.items() if k in self.revealed},
            "locks": {str(k): v for k, v in self.locks.items()},
            "question": {k: q[k] for k in ("id", "category", "text", "options")} if self.phase == "question" else None,
            "result": self.result, "dice": self.dice, "winner": self.winner, "events": self.events,
        }
