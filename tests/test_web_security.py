"""Contrôles de contrat et de sécurité statique de la plateforme web."""
from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
SCHEMA = (ROOT / "supabase" / "schema.sql").read_text(encoding="utf-8").lower()


class WebSecurityContractTests(unittest.TestCase):
    def test_release_version_is_consistent(self):
        self.assertIn("const APP_VERSION='1.8.2';", HTML)
        self.assertIn("VERSION 1.8.2", HTML)
        self.assertIn("doctorat 1.8.2", HTML)

    def test_no_service_role_secret_in_browser_bundle(self):
        lowered = HTML.lower()
        self.assertNotIn("service_role", lowered)
        self.assertNotIn("supabase_secret_key", lowered)

    def test_suggestions_keep_public_insert_and_admin_only_read(self):
        self.assertIn("enable row level security", SCHEMA)
        self.assertIn("grant insert on public.suggestion_box to anon, authenticated", SCHEMA)
        self.assertIn("only admins can read ideas", SCHEMA)
        self.assertIn("where a.user_id = auth.uid()", SCHEMA)
        self.assertNotIn("grant select on public.suggestion_box to anon", SCHEMA)

    def test_suggestion_length_is_checked_in_browser_and_database(self):
        self.assertIn('maxlength="30"', HTML)
        self.assertIn("suggestion.length>30", HTML)
        self.assertIn("varchar(30)", SCHEMA)
        self.assertIn("char_length(btrim(suggestion)) between 1 and 30", SCHEMA)

    def test_admin_output_escapes_candidate_suggestions(self):
        self.assertIn("function escapeHtml", HTML)
        self.assertIn("escapeHtml(i.suggestion)", HTML)

    def test_language_exam_preparation_uses_the_sessions_quiz_engine(self):
        self.assertIn('option value="lang_fr"', HTML)
        self.assertIn('option value="lang_ar"', HTML)
        self.assertIn('option value="lang_en"', HTML)
        self.assertIn('id="sessionSubSpecialty"', HTML)
        self.assertIn('function selectedLanguage()', HTML)
        self.assertNotIn('id="sessionLanguage"', HTML)
        self.assertIn("data/questions_langues.json", HTML)
        self.assertNotIn("languageDoctoralPrep", HTML)
        self.assertNotIn("renderLanguagePrep", HTML)

    def test_language_question_bank_has_french_arabic_and_english_quizzes(self):
        bank = json.loads((ROOT / "data" / "questions_langues.json").read_text(encoding="utf-8"))
        self.assertEqual({language: 100 for language in ("fr", "ar", "en")},
                         {language: sum(q.get("language") == language for q in bank["questions"])
                          for language in ("fr", "ar", "en")})
        for question in bank["questions"]:
            self.assertTrue(question["prompt"].strip())
            self.assertTrue(question["explanation"].strip())
            self.assertIn(question["answer"], ("A", "B", "C", "D"))
            self.assertEqual(set(question["choices"]), {"A", "B", "C", "D"})


if __name__ == "__main__":
    unittest.main()
