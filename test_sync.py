import unittest

from sync import CHINESE, build, chinese, chinese_feed


def sample():
    version = dict(version="1.0", versionCode=0, timestamp=1750000000,
                   zipUrl="https://github.com/example/app/releases/download/v1/m.zip")
    module = dict(id="test", name="Test", author="Example", description="测试用例",
                  track=dict(source="https://github.com/example/app", verified=True),
                  versions=[version])
    return dict(id="shizusu-modules", metadata=dict(version=1, timestamp=1750000010),
                modules=[module])


class FeedTests(unittest.TestCase):
    def test_missing_type_and_original_release(self):
        feed = sample()
        row = build(feed)["modules"][0]
        self.assertEqual(row["track"]["type"], "ONLINE_ZIP")
        self.assertEqual(row["versions"][0]["zipUrl"], feed["modules"][0]["versions"][0]["zipUrl"])
        self.assertEqual(row["versionCode"], 0)
        self.assertNotIn("verified", row["track"])
        self.assertIn(CHINESE, row["categories"])

    def test_other_downloads_and_disabled_items(self):
        feed = sample()
        other = sample()["modules"][0]
        other["versions"][0]["zipUrl"] += ".apk"
        feed["modules"].extend([other, {"track": {"enable": False}}])
        self.assertEqual(len(build(feed)["modules"]), 1)

    def test_mismatched_release_repository(self):
        feed = sample()
        feed["modules"][0]["track"]["source"] = "https://github.com/example/another"
        with self.assertRaises(ValueError):
            build(feed)

    def test_duplicate_or_empty_catalog(self):
        feed = sample()
        feed["modules"] *= 2
        with self.assertRaises(ValueError):
            build(feed)
        feed["modules"].clear()
        with self.assertRaises(ValueError):
            build(feed)

    def test_languages(self):
        self.assertTrue(chinese("Android 天气工具"))
        self.assertFalse(chinese("Android tool"))
        self.assertFalse(chinese("音声を変更する"))

    def test_chinese_feed_preserves_original_entries(self):
        catalog = sample()
        second = sample()["modules"][0]
        second.update(id="test2", description="English only")
        catalog["modules"].append(second)
        full = build(catalog)
        zh = chinese_feed(full)
        self.assertEqual(len(full["modules"]), 2)
        self.assertEqual(zh["modules"], [full["modules"][0]])
        self.assertEqual(zh["metadata"], full["metadata"])
        self.assertNotEqual(zh["id"], full["id"])


if __name__ == "__main__":
    unittest.main()
