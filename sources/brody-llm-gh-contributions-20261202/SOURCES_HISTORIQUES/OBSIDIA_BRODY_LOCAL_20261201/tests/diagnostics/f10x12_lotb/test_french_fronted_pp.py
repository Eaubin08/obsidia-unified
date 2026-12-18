from app.semantic.lattice.french_grammar import parse_utterance


class TestFrenchFrontedObliqueX12:
    def _frame(self, text):
        return parse_utterance(text, language="fr")

    def _groups(self, frame):
        analysis = frame.structural_analysis
        return analysis, {item["id"]: item for item in analysis.get("groups", [])}

    def _dependency(self, analysis, groups, relation, head_raw, dependent_raw):
        for dep in analysis.get("dependencies", []):
            if dep.get("relation") != relation:
                continue
            head = groups.get(dep.get("head"), {})
            dependent = groups.get(dep.get("dependent"), {})
            if head.get("raw", "").casefold() == head_raw.casefold() and dependent.get("raw", "").casefold() == dependent_raw.casefold():
                return dep
        return None

    def _assert_fronted(self, text, pp_text, subject_text):
        frame = self._frame(text)
        analysis, groups = self._groups(frame)
        pp = next(g for g in groups.values() if g.get("kind") == "PP" and g.get("raw") == pp_text)
        np = next(g for g in groups.values() if g.get("kind") == "NP" and g.get("id") in pp.get("children", []))
        vp = next(g for g in groups.values() if g.get("kind") == "VP" and g.get("predicate_ref") == pp.get("predicate_ref"))
        self.assertEqual(pp["function"], "OBLIQUE")
        self.assertEqual(pp["source_rule"], "existing_fronted_oblique_attachment")
        self.assertIsNotNone(self._dependency(analysis, groups, "OBLIQUE", vp["raw"], pp_text))
        self.assertIsNotNone(self._dependency(analysis, groups, "OBLIQUE_COMPLEMENT", pp_text, np["raw"]))
        self.assertEqual(frame.raw[pp["span"][0]:pp["span"][1]], pp_text)
        self.assertIsNotNone(self._dependency(analysis, groups, "SUBJECT", vp["raw"], subject_text))
        self.assertFalse(pp.get("verified_fact", False))
        self.assertEqual(frame.boundary["decision_authority"], "KX108_ONLY")
        self.assertFalse(frame.boundary["memory_write"])
        self.assertFalse(frame.boundary["emits_act"])
        self.assertFalse(frame.boundary["kernel_mutation"])
        return frame, analysis, groups, pp

    def assertEqual(self, actual, expected, msg=None):
        assert actual == expected, msg or f"{actual!r} != {expected!r}"

    def assertIsNotNone(self, value, msg=None):
        assert value is not None, msg or "unexpected None"

    def assertFalse(self, value, msg=None):
        assert not value, msg or f"unexpected truthy value {value!r}"

    def assertTrue(self, value, msg=None):
        assert value, msg or "unexpected false value"

    def test_fronted_pp_has_same_oblique_relations_as_postposed(self):
        frame, analysis, groups, _ = self._assert_fronted("Dans le parc, Nous marchions.", "Dans le parc", "Nous")
        self.assertEqual(frame.raw, "Dans le parc, Nous marchions.")
        post = self._frame("Nous marchions dans le parc.")
        post_analysis, post_groups = self._groups(post)
        post_pp = next(g for g in post_groups.values() if g.get("kind") == "PP" and g.get("raw", "").casefold() == "dans le parc")
        self.assertEqual(post_pp["function"], "OBLIQUE")
        post_vp = next(g for g in post_groups.values() if g.get("kind") == "VP")
        self.assertIsNotNone(self._dependency(post_analysis, post_groups, "OBLIQUE", post_vp["raw"], post_pp["raw"]))

    def test_fronted_negative_imperfect_pp_is_preserved(self):
        frame, analysis, groups, pp = self._assert_fronted("Vers le parc, Je ne marchais pas.", "Vers le parc", "Je")
        self.assertTrue(any(t.get("raw", "").casefold() == "pas" for t in analysis.get("tokens", [])))
        self.assertTrue(any(s.get("polarity") == "negative" and s.get("negator") == "pas" for s in analysis.get("scopes", [])))

    def test_fronted_prepositions_from_existing_pp_reader(self):
        cases = (
            ("Dans le jardin, Paul marche.", "Dans le jardin", "Paul"),
            ("Sur la route, Il marche.", "Sur la route", "Il"),
            ("Vers la porte, Nous marchons.", "Vers la porte", "Nous"),
            ("Dans la forêt, Elle marchait.", "Dans la forêt", "Elle"),
        )
        for text, pp_text, subject in cases:
            self._assert_fronted(text, pp_text, subject)

    def test_fronted_pp_without_comma_is_not_attached_across_boundary(self):
        frame = self._frame("Dans le parc; Paul marche.")
        analysis, groups = self._groups(frame)
        pp = next(g for g in groups.values() if g.get("kind") == "PP")
        self.assertEqual(pp["function"], "ELLIPTICAL_OBLIQUE")
        self.assertEqual(pp.get("predicate_ref"), None)
        self.assertFalse(any(d.get("relation") == "OBLIQUE" and d.get("dependent") == pp["id"] for d in analysis["dependencies"]))

    def test_fronted_pp_does_not_choose_a_member_of_coordination(self):
        frame = self._frame("Dans le parc, Paul marche et Marie court.")
        analysis, groups = self._groups(frame)
        pp = next(g for g in groups.values() if g.get("kind") == "PP")
        self.assertEqual(pp["function"], "ELLIPTICAL_OBLIQUE")
        self.assertEqual(pp.get("predicate_ref"), None)
        self.assertFalse(any(d.get("relation") == "OBLIQUE" and d.get("dependent") == pp["id"] for d in analysis["dependencies"]))

    def test_no_admissible_predicate_leaves_pp_unattached(self):
        frame = self._frame("Dans le parc, Paul.")
        analysis, groups = self._groups(frame)
        pp = next(g for g in groups.values() if g.get("kind") == "PP")
        self.assertEqual(pp["function"], "ELLIPTICAL_OBLIQUE")
        self.assertEqual(pp.get("predicate_ref"), None)
        self.assertFalse(any(d.get("relation") == "OBLIQUE" and d.get("dependent") == pp["id"] for d in analysis["dependencies"]))

    def test_no_pp_control_remains_without_oblique(self):
        frame = self._frame("Nous marchions.")
        analysis, _ = self._groups(frame)
        self.assertTrue(any(d.get("relation") == "SUBJECT" for d in analysis["dependencies"]))
        self.assertFalse(any(d.get("relation") in {"OBLIQUE", "OBLIQUE_COMPLEMENT", "DIRECT_OBJECT"} for d in analysis["dependencies"]))