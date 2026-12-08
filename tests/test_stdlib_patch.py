from unittest import TestCase

import stdlib_patch


class TestComprehensions(TestCase):
    def test_list(self):
        with self.subTest("Simple"):
            self.assertEqual([i for i in range(3)], stdlib_patch.lcomp(None, range(3)))        
        with self.subTest("conditional"):
            self.assertEqual([i for i in range(10) if i % 2], stdlib_patch.lcomp(None, range(10), lambda x: x % 2))
        with self.subTest("handler"):
            self.assertEqual([(i - 1, i * 2) for i in range(4)], stdlib_patch.lcomp(lambda x: (x-1, x*2), range(4)))
        with self.subTest("handled, conditionally"):
            self.assertEqual([i * 3 for i in range(10) if not i % 3], stdlib_patch.lcomp(lambda x: x * 3, range(10), lambda x: not x % 3))
    def test_list_idx_getter(self):
        def primeCheck(val: int) -> bool:
            if val < 1:
                return False
            for a in range(2, val):
                for b in range(2, val):
                    if a * b == val:
                        return False
                    elif a*b > val:
                        continue
            return True
        self.assertEqual([1, 2,3, 5, 7], stdlib_patch.lcomp_idx_getter(range(10), [-14, 1, 2, 3, 5, 7, 32]))

        self.assertEqual([1, 2, 3, 5, 7], stdlib_patch.lcomp_idx_getter(range(25), list(range(10)), primeCheck))


class TestFormat(TestCase):
    def test_non_matching(self):
        template ="foo%pbar"
        self.assertEqual(stdlib_patch.format(template), template)

        with self.assertRaises(ZeroDivisionError):
            stdlib_patch.format(template, "cheese")
    def test_single(self):
        val = "hooves"
        for case_name, template, expected in [
            ("beginning", "%s are cool", "hooves are cool"),
            ("middle", "Farriers work on %s all the time", "Farriers work on hooves all the time"),
            ("end", "I crave %s", "I crave hooves"),
        ]: 
            with self.subTest(case_name, template=template, expected=expected):
                self.assertEqual(stdlib_patch.format(template, val), expected)

class TestSplit(TestCase):
    def test_single_char(self):
        with self.subTest("no split"):
            source = "heebeydoobie"
            self.assertEqual(
                stdlib_patch.split(source, "+"), [source])
        with self.subTest("single"):
            source = "spam&sausages"
            self.assertEqual(
                stdlib_patch.split(source, "&"), ["spam", "sausages"])
        with self.subTest("multiple"):
            source = "foo:bar:baz"
            self.assertEqual(
                stdlib_patch.split(source, ":"), ["foo", "bar", "baz"])

        
        with self.subTest("at beginning"):
            source = "*meep*moop*mop"
            self.assertEqual(stdlib_patch.split(source, "*"), ["", "meep", "moop", "mop"])

        with self.subTest("at end"):
            source = "meep/moop/mop/"
            self.assertEqual(stdlib_patch.split(source, "/"), ["meep", "moop", "mop", ""])


        with self.subTest("at beginning and end"):
            source = "^meep^moop^mop^"
            self.assertEqual(stdlib_patch.split(source, "^"), ["", "meep", "moop", "mop", ""])

    def test_multi_char(self):
        with self.subTest("format-like"):
            source = "Farriers work on %s all the time"
            self.assertEqual(stdlib_patch.split(source, "%s"), [ "Farriers work on ", " all the time"])

        with self.subTest("no split"):
            source = "heebeydoobie"
            self.assertEqual(stdlib_patch.split(source, "ssss"), [source])
        with self.subTest("no split, longer split than source"):
            source = "uh"
            self.assertEqual(stdlib_patch.split(source, "well, this shouldn't hit"), [source])
        with self.subTest("single"):
            source = "spamhorpsausages"
            self.assertEqual(stdlib_patch.split(source, "horp"), ["spam", "sausages"])
        with self.subTest("multiple"):
            source = "foo:Dbar:Dbaz"
            self.assertEqual(stdlib_patch.split(source, ":D"), ["foo", "bar", "baz"])

        
        with self.subTest("at beginning"):
            source = "humeephumoophumop"
            self.assertEqual(stdlib_patch.split(source, "hu"), ["", "meep", "moop", "mop"])

        with self.subTest("at end"):
            source = "meep***m**p***m*p/***"
            self.assertEqual(stdlib_patch.split(source, "***"), ["meep", "m**p", "m*p/", ""])


        with self.subTest("at beginning and end"):
            source = "!@#meep!@#moop!@#mop!@#"
            self.assertEqual(stdlib_patch.split(source, "!@#"), ["", "meep", "moop", "mop", ""])


    def test_multi_split(self):

        with self.subTest("format-string like"):
            source = "I crave %s"
            self.assertEqual(stdlib_patch.multi_split(source, ["%d", "%s"]), ["I crave ", ""])