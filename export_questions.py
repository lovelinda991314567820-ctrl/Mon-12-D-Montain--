"""把原程式 snakes_ladders_quiz.py 的題庫匯出成 questions.json(部署到 Render 時不必再帶原程式)。
用法:python tools/export_questions.py [原程式路徑]    (預設找專案根目錄或 original/ 內的 snakes_ladders_quiz.py)"""
import importlib.util
import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import engine, questions   # noqa: E402


def export(src=None, out=os.path.join(ROOT, "questions.json")):
    if src:
        spec = importlib.util.spec_from_file_location("snakes_ladders_quiz", src); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        items = list(m.GENERATED_QUESTIONS) + list(m.ORIGINAL_QUESTIONS)
    else:
        items = questions.items_from_original()
    if not items:
        raise SystemExit("找不到原程式或題庫是空的:請把 snakes_ladders_quiz.py 放到專案根目錄或 original/,或在參數指定路徑")
    for i, it in enumerate(items, 1):                      # 驗證每題(選項不重複、不含正解)
        engine.make_question(f"Q{i:03d}", it, random.Random(1))
    data = [dict(category=c, text=t, answer=a, wrong=w, explanation=e) for c, t, a, w, e in items]
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return len(data)


if __name__ == "__main__":
    print(f"已匯出 {export(sys.argv[1] if len(sys.argv) > 1 else None)} 題到 questions.json")
