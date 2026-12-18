# -*- coding: utf-8 -*-
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import groupchat  # noqa: E402


class GroupChatTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="taskflow-test-")
        self.cfg_path = os.path.join(self.tmp, "config.json")
        self.out_dir = os.path.join(self.tmp, "out")
        self._orig_cfg = groupchat.CONFIG_FILE
        groupchat.CONFIG_FILE = self.cfg_path
        self._write_config({"rounds": 3, "output_dir": self.out_dir})

    def tearDown(self):
        groupchat.CONFIG_FILE = self._orig_cfg
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_config(self, data):
        with open(self.cfg_path, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def _run(self, **kwargs):
        buf = io.StringIO()
        with redirect_stdout(buf):
            groupchat.cmd_task(SimpleNamespace(**kwargs))
        return buf.getvalue()

    def _task_dirs(self):
        return [n for n in os.listdir(self.out_dir)
                if os.path.isdir(os.path.join(self.out_dir, n))]

    def test_load_config_defaults_and_custom(self):
        os.remove(self.cfg_path)
        cfg = groupchat.load_config()
        self.assertEqual(cfg["rounds"], 3)
        self.assertEqual(cfg["output_dir"], "~/herdr-tasks")

        os.remove(self.cfg_path) if os.path.exists(self.cfg_path) else None
        with open(self.cfg_path, "w", encoding="utf-8") as f:
            f.write("{broken")
        self.assertEqual(groupchat.load_config()["rounds"], 3)

        self._write_config({"rounds": 5, "output_dir": self.out_dir})
        cfg = groupchat.load_config()
        self.assertEqual(cfg["rounds"], 5)
        self.assertEqual(cfg["output_dir"], self.out_dir)

    def test_make_task_name(self):
        tid = groupchat.make_task_name("saas review / 架构?")
        self.assertRegex(tid, r"-\d{12}$")
        self.assertTrue(tid.startswith("saas-review-架构"))
        self.assertNotIn("/", tid)
        self.assertNotIn("?", tid)

    def test_task_new_creates_skeleton(self):
        out = self._run(task_cmd="new", name="测试任务")
        self.assertIn("已创建", out)
        tdir = os.path.join(self.out_dir, self._task_dirs()[0])
        self.assertTrue(os.path.isfile(os.path.join(tdir, "task.md")))
        self.assertTrue(os.path.isdir(os.path.join(tdir, "outbox")))
        self.assertEqual(os.listdir(os.path.join(tdir, "outbox")), [])
        meta = json.load(open(os.path.join(tdir, "meta.json"), encoding="utf-8"))
        self.assertEqual(meta["status"], "active")
        self.assertEqual(meta["title"], "测试任务")
        cur = open(groupchat.current_task_file(), encoding="utf-8").read()
        self.assertEqual(cur, os.path.basename(tdir))

    def test_task_bind_creates_worker_dir(self):
        self._run(task_cmd="new", name="bind-test")
        tid = self._task_dirs()[0]
        out = self._run(task_cmd="bind", name=tid, worker="w-pi",
                        tab_id="w1:t1", pane_id="w1:p1", agent="pi")
        self.assertIn("w-pi", out)
        tdir = os.path.join(self.out_dir, tid)
        self.assertTrue(os.path.isdir(os.path.join(tdir, "outbox", "w-pi")))
        meta = json.load(open(os.path.join(tdir, "meta.json"), encoding="utf-8"))
        self.assertEqual(meta["workers"]["w-pi"]["tab_id"], "w1:t1")

    def test_task_list_and_rm(self):
        self._run(task_cmd="new", name="list-test")
        tid = self._task_dirs()[0]
        self._run(task_cmd="bind", name=tid, worker="w-pi",
                  tab_id="w1:t1", pane_id="w1:p1", agent="pi")
        out = self._run(task_cmd="list")
        self.assertIn(tid, out)

        out = self._run(task_cmd="rm", name=tid)
        self.assertIn("task.md", out)
        self.assertFalse(os.path.exists(os.path.join(self.out_dir, tid)))
        self.assertFalse(os.path.exists(groupchat.current_task_file()))

    def test_cmd_round_uses_config_rounds(self):
        self._write_config({"rounds": 2, "output_dir": self.out_dir})
        calls = []
        orig = (groupchat.load_roster, groupchat.load_room,
                groupchat.run_round, groupchat.load_config)
        groupchat.load_roster = lambda: {"speakers": [], "observers": []}
        groupchat.load_room = lambda: [{"seq": 1, "from": "user", "text": "hi"}]
        groupchat.run_round = lambda roster, msgs, timeout: calls.append(1) or 0
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                groupchat.cmd_round(SimpleNamespace(rounds=None, timeout=1.0))
            self.assertEqual(len(calls), 2)
        finally:
            (groupchat.load_roster, groupchat.load_room,
             groupchat.run_round, groupchat.load_config) = orig


if __name__ == "__main__":
    unittest.main()
