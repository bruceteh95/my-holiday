import datetime as dt
import unittest

import generate


class GenerateTest(unittest.TestCase):
    def test_translate_suffix(self):
        names, missing = {"Vesak Day": "卫塞节"}, set()
        self.assertEqual(generate.translate("Vesak Day (observed)", names, missing), ("卫塞节补假", False))
        self.assertEqual(generate.translate("Vesak Day (observed, estimated)", names, missing), ("卫塞节补假（预估）", True))
        self.assertEqual(generate.translate("New Thing", names, missing), ("New Thing", False))
        self.assertEqual(missing, {"New Thing"})

    def test_build_has_manual_fixes(self):
        data, _ = generate.build(dt.date(2026, 6, 1))
        kdh = {(p["date"], p["name"]) for p in data["public"] if p["states"] == "*" or "KDH" in p["states"]}
        self.assertIn(("2026-02-01", "大宝森节"), kdh)  # add 生效
        # 吉打星期五、六休息：落在星期五的补到星期日，落在星期日的不补
        self.assertIn(("2026-05-03", "劳动节补假"), kdh)
        self.assertIn(("2026-12-27", "圣诞节补假"), kdh)
        self.assertNotIn(("2026-02-02", "大宝森节补假"), kdh)
        added = next(p for p in data["public"] if (p["date"], p["name"]) == ("2027-06-08", "伊斯兰新年补假"))
        self.assertNotIn("KTN", added["states"])  # 只补给星期日休息的州
        self.assertTrue(any(s["group"] == "A" for s in data["school"]))


if __name__ == "__main__":
    unittest.main()
