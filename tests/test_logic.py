import os
import tempfile
import unittest

os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="levelup-bot-")
os.environ.setdefault("BOT_TOKEN", "0:ci")
os.environ.setdefault("ADMIN_ID", "0")

import bot


class ContentTests(unittest.TestCase):
    def test_courses_have_copy(self):
        courses = bot.CONTENT["courses"]
        self.assertGreaterEqual(set(courses), {"milliy", "sat", "basic"})
        for key, course in courses.items():
            self.assertTrue(course.get("title"), key)
            self.assertTrue(course.get("text"), key)

    def test_messages_format(self):
        bot.CONTENT["welcome"].format(name="Ali")
        bot.CONTENT["followup_1"].format(name="Ali")
        bot.CONTENT["followup_2"].format(name="Ali")
        self.assertIn("Instagram", bot.CONTENT["contact"])

    def test_questions(self):
        self.assertGreaterEqual(set(bot.QUESTIONS), {"milliy", "sat"})
        for track, items in bot.QUESTIONS.items():
            self.assertGreaterEqual(len(items), bot.QUESTIONS_PER_TEST, track)
            for item in items:
                self.assertTrue(item["q"])
                self.assertGreaterEqual(len(item["options"]), 2)
                self.assertIsInstance(item["answer"], int)
                self.assertGreaterEqual(item["answer"], 0)
                self.assertLess(item["answer"], len(item["options"]))


class MathTests(unittest.TestCase):
    def test_equation(self):
        self.assertIn("x = 2", bot.solve_math("2x+3=7"))

    def test_arithmetic(self):
        self.assertIn("18", bot.solve_math("3*(4+2)"))

    def test_derivative(self):
        self.assertIn("2*x", bot.solve_math("hosila x^2"))

    def test_rejects_code(self):
        with self.assertRaises(Exception):
            bot.solve_math("__import__('os').system('echo no')")

    def test_rejects_long_input(self):
        with self.assertRaises(ValueError):
            bot.solve_math("1+" * 200)


class DatabaseTests(unittest.TestCase):
    def test_init_and_migrate(self):
        bot.init_db()
        bot.migrate_db()
        bot.migrate_db()
        with bot.db() as connection:
            connection.execute(
                "INSERT INTO users (user_id, first_name, username, source) VALUES (?,?,?,?)",
                (1, "Ali", "ali", "ig_bio"),
            )
            count = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
