"""The structure comparison must keep measuring what it claims, with no model call."""
import unittest

import structure_compare as sc


class StructureComparisonTests(unittest.TestCase):
    def rows(self, name):
        case = next(c for c in sc.CASES if c["name"] == name)
        return {s: sc.measure(case, s) for s in ("A", "B")}

    def test_reflection_places_a_renamed_field_without_another_extraction(self):
        rows = self.rows("필드 이름만 다름(변환 가능)")
        self.assertEqual(rows["A"]["unsupported"], 1)
        self.assertEqual(rows["B"]["unsupported"], 0)
        self.assertEqual(rows["B"]["facts"], rows["A"]["facts"] + 1)
        self.assertEqual(rows["B"]["type_in"], rows["A"]["type_in"] - 1)
        self.assertEqual((rows["B"]["extraction_calls"], rows["B"]["correction_calls"]), (1, 1))

    def test_no_structure_accepts_an_ungrounded_value(self):
        for name in ("근거 없는 값", "같은 필드 충돌"):
            with self.subTest(case=name):
                for structure, row in self.rows(name).items():
                    self.assertEqual(row["ungrounded_facts"], 0, structure)
        self.assertEqual(self.rows("근거 없는 값")["A"]["facts"], 0)

    def test_conflicting_values_are_not_silently_resolved(self):
        for structure, row in self.rows("같은 필드 충돌").items():
            self.assertEqual(row["facts"], 1, structure)   # one value, kept for confirmation
            self.assertEqual(row["confirm"], 1, structure)

    def test_reflection_costs_nothing_extra_when_every_field_is_known(self):
        rows = self.rows("정상 후보")
        self.assertEqual(rows["A"], {**rows["B"], "structure": "A", "correction_calls": 0})
        self.assertEqual(rows["B"]["correction_calls"], 0)


if __name__ == "__main__":
    unittest.main()
