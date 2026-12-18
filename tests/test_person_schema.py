from __future__ import annotations

import json
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PERSON_ID = "https://augak.github.io/#person"


class JsonLdParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._inside = False
        self._buffer: list[str] = []
        self.blocks: list[dict] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "script" and values.get("type") == "application/ld+json":
            self._inside = True
            self._buffer = []

    def handle_data(self, data: str) -> None:
        if self._inside:
            self._buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._inside:
            raw = "".join(self._buffer).strip()
            if raw:
                self.blocks.append(json.loads(raw))
            self._inside = False
            self._buffer = []


def read_json_ld(filename: str) -> list[dict]:
    parser = JsonLdParser()
    parser.feed((ROOT / filename).read_text(encoding="utf-8"))
    parser.close()
    return parser.blocks


class PersonalSchemaTests(unittest.TestCase):
    def test_homepage_has_complete_person_entity(self) -> None:
        blocks = read_json_ld("index.html")
        people = [item for item in blocks if item.get("@type") == "Person"]
        self.assertEqual(len(people), 1)
        person = people[0]
        self.assertEqual(person.get("@id"), PERSON_ID)
        self.assertEqual(person.get("name"), "Kastine Augak")
        self.assertIn("Kamulindwa Augustine", person.get("alternateName", []))
        self.assertTrue(person.get("image"))
        self.assertTrue(person.get("jobTitle"))
        self.assertTrue(person.get("knowsAbout"))
        self.assertTrue(person.get("worksFor"))
        self.assertTrue(person.get("sameAs"))
        links = person["sameAs"]
        self.assertEqual(len(links), len(set(links)))
        self.assertTrue(all(link.startswith("https://") for link in links))

    def test_about_profile_references_same_person_entity(self) -> None:
        blocks = read_json_ld("about.html")
        profiles = [item for item in blocks if item.get("@type") == "ProfilePage"]
        self.assertEqual(len(profiles), 1)
        person = profiles[0].get("mainEntity", {})
        self.assertEqual(person.get("@id"), PERSON_ID)

    def test_ventures_page_references_the_canonical_person(self) -> None:
        blocks = read_json_ld("ventures.html")
        pages = [item for item in blocks if item.get("@type") == "CollectionPage"]
        self.assertEqual(len(pages), 1)
        self.assertEqual(pages[0].get("about", {}).get("@id"), PERSON_ID)

    def test_homepage_and_about_canonicalize_to_the_main_site(self) -> None:
        self.assertIn(
            '<link rel="canonical" href="https://augak.github.io/">',
            (ROOT / "index.html").read_text(encoding="utf-8"),
        )
        self.assertIn(
            '<link rel="canonical" href="https://augak.github.io/about.html">',
            (ROOT / "about.html").read_text(encoding="utf-8"),
        )

    def test_person_schema_uses_main_identity_and_company_homepage(self) -> None:
        person = next(
            item for item in read_json_ld("index.html") if item.get("@type") == "Person"
        )
        self.assertEqual(person.get("url"), "https://augak.github.io/")
        organizations = person.get("worksFor", [])
        self.assertTrue(organizations)
        self.assertEqual(organizations[0].get("name"), "SomaGPT")
        self.assertEqual(organizations[0].get("url"), "https://soma-gpt.netlify.app/")
        self.assertFalse(any(link.endswith("/team") for link in person["sameAs"]))

    def test_person_identity_id_is_unified_across_profile_pages(self) -> None:
        for filename in (
            "index.html", "about.html", "who-i-am.html", "connect.html",
            "blog.html", "blog/index.html", "contact.html", "media-hub.html",
            "ventures.html", "work.html",
        ):
            with self.subTest(filename=filename):
                text = (ROOT / filename).read_text(encoding="utf-8")
                self.assertNotIn("https://augak.github.io/kastineaugak.github.io/#person", text)

    def test_all_kastine_person_entities_use_the_shared_id(self) -> None:
        def people(value):
            if isinstance(value, dict):
                if value.get("@type") == "Person" and value.get("name") == "Kastine Augak":
                    yield value
                for child in value.values():
                    yield from people(child)
            elif isinstance(value, list):
                for child in value:
                    yield from people(child)

        found = 0
        for path in ROOT.rglob("*.html"):
            if ".git" in path.parts:
                continue
            relative = path.relative_to(ROOT).as_posix()
            for block in read_json_ld(relative):
                for person in people(block):
                    found += 1
                    with self.subTest(path=relative):
                        self.assertEqual(person.get("@id"), PERSON_ID)
        self.assertGreater(found, 0)

    def test_all_json_ld_blocks_are_valid_json(self) -> None:
        for filename in ("index.html", "about.html", "ventures.html"):
            with self.subTest(filename=filename):
                self.assertTrue(read_json_ld(filename))


if __name__ == "__main__":
    unittest.main()
