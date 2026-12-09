"""Tests : python -m unittest -v   (depuis le dossier olbap/)"""
import base64
import os
import tempfile
import unittest
from datetime import datetime

os.environ["OLBAP_VAULT"] = tempfile.mkdtemp()
os.environ["OLBAP_PASSWORD"] = "test-é"
import app as olbap  # noqa: E402
import notes  # noqa: E402

AUTH = {"Authorization": "Basic " + base64.b64encode("olbap:test-é".encode()).decode()}


def write(vault, rel, text):
    path = os.path.join(vault, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class Notes(unittest.TestCase):
    def setUp(self):
        self.vault = tempfile.mkdtemp()

    def test_idee_datee_puis_relue(self):
        notes.add_idea(self.vault, "première", now=datetime(2026, 12, 9, 8, 0))
        notes.add_idea(self.vault, "FLO : relance\nà J+3", now=datetime(2026, 12, 9, 9, 30))
        with open(os.path.join(self.vault, notes.IDEAS), encoding="utf-8") as f:
            self.assertEqual(f.read(), "# Idées\n\n- 2026-12-09 08:00 · première\n- 2026-12-09 09:30 · FLO : relance à J+3\n")
        self.assertEqual(notes.last_ideas(self.vault)[0], {"title": "2026-12-09 09:30", "body": "FLO : relance à J+3"})

    def test_fichier_edite_sans_retour_final(self):
        write(self.vault, notes.IDEAS, "# Idées\n- ajoutée dans Obsidian")
        notes.add_idea(self.vault, "nouvelle")
        self.assertEqual([i["body"] for i in notes.last_ideas(self.vault)], ["nouvelle", "ajoutée dans Obsidian"])

    def test_idee_vide_refusee(self):
        with self.assertRaises(ValueError):
            notes.add_idea(self.vault, "  \n ")

    def test_recherche_sans_accents_et_dossiers_caches_ignores(self):
        write(self.vault, "Projets/FLO/relances.md", "# Relances\nRelancer le devis après trois jours\n")
        write(self.vault, ".obsidian/cache.md", "devis relancer")
        write(self.vault, "Cours/maths.md", "rien à voir")
        items, total = notes.search(self.vault, "DEVIS apres")
        self.assertEqual(total, 1)
        self.assertEqual(items[0], {"title": "Projets/FLO/relances.md:2", "body": "Relancer le devis après trois jours"})
        self.assertEqual(notes.search(self.vault, "flo relances")[1], 1)  # le chemin compte aussi


class Api(unittest.TestCase):
    def setUp(self):
        olbap.VAULT = tempfile.mkdtemp()
        self.c = olbap.app.test_client()

    def post(self, line, headers=AUTH):
        return self.c.post("/api/cmd", json={"line": line}, headers=headers)

    def test_mot_de_passe_obligatoire(self):
        self.assertEqual(self.c.get("/").status_code, 401)
        self.assertEqual(self.post("/i x", headers={}).status_code, 401)
        self.assertEqual(self.c.get("/", headers=AUTH).status_code, 200)

    def test_formulaire_venu_d_ailleurs_refuse(self):
        r = self.c.post("/api/cmd", data="line=/i piege", headers={**AUTH, "Content-Type": "text/plain"})
        self.assertEqual(r.status_code, 415)
        self.assertFalse(os.path.exists(os.path.join(olbap.VAULT, notes.IDEAS)))

    def test_capture_puis_recherche(self):
        r = self.post("/i FLO : tester une relance automatique trois jours après un devis").get_json()
        self.assertTrue(r["ok"])
        r = self.post("/s relance devis").get_json()
        self.assertEqual(r["items"][0]["title"], "Idées.md:3")
        self.assertEqual(self.post("/I").get_json()["items"][0]["body"][:5], "FLO :")

    def test_commande_inconnue_jamais_executee(self):
        r = self.post("rm -rf /").get_json()
        self.assertFalse(r["ok"])
        self.assertIn("inconnue", r["text"])


if __name__ == "__main__":
    unittest.main()
