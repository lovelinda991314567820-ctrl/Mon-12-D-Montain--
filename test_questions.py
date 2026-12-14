import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import questions, export_questions

class Loader(unittest.TestCase):
    def test_fallback_sample(self):
        with tempfile.TemporaryDirectory() as d: self.assertEqual(questions.load_items(d), questions.SAMPLE)
    def test_original_in_root_or_original_folder_then_export_then_json_first(self):
        for sub in ("", "original"):
            with tempfile.TemporaryDirectory() as d:
                os.makedirs(os.path.join(d, sub), exist_ok=True)
                open(os.path.join(d, sub, "snakes_ladders_quiz.py"), "w", encoding="utf-8").write(
                    'GENERATED_QUESTIONS=[("甲","題1","對",["a","b","c"],"解")]\nORIGINAL_QUESTIONS=[("乙","題2","對2",["d","e","f"],"解2")]\n')
                self.assertEqual([i[1] for i in questions.load_items(d)], ["題1", "題2"])
                out = os.path.join(d, "questions.json"); n = export_questions.export(os.path.join(d, sub, "snakes_ladders_quiz.py"), out)
                self.assertEqual(n, 2); self.assertEqual(json.load(open(out, encoding="utf-8"))[0]["wrong"], ["a", "b", "c"])
                os.remove(os.path.join(d, sub, "snakes_ladders_quiz.py"))              # 沒有原程式也能用 json
                self.assertEqual([i[2] for i in questions.load_items(d)], ["對", "對2"])
    def test_export_rejects_bad_question(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "snakes_ladders_quiz.py"); open(p, "w", encoding="utf-8").write('GENERATED_QUESTIONS=[("甲","題","對",["對","b","c"],"解")]\nORIGINAL_QUESTIONS=[]\n')
            with self.assertRaises(ValueError): export_questions.export(p, os.path.join(d, "o.json"))

if __name__ == "__main__": unittest.main()
