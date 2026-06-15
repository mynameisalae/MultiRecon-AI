from __future__ import annotations

import unittest

from multiRecon.utils.scope import ScopeValidator, target_to_host


class ScopeValidatorTests(unittest.TestCase):
    def test_domain_scope_includes_subdomains(self) -> None:
        validator = ScopeValidator(["example.com"])

        self.assertTrue(validator.contains("example.com"))
        self.assertTrue(validator.contains("api.example.com"))
        self.assertTrue(validator.contains("https://admin.example.com/login"))
        self.assertFalse(validator.contains("example.org"))

    def test_wildcard_scope_excludes_apex(self) -> None:
        validator = ScopeValidator(["*.internal.test"])

        self.assertTrue(validator.contains("api.internal.test"))
        self.assertFalse(validator.contains("internal.test"))

    def test_cidr_scope(self) -> None:
        validator = ScopeValidator(["192.168.10.0/24"])

        self.assertTrue(validator.contains("192.168.10.42"))
        self.assertFalse(validator.contains("192.168.11.42"))

    def test_target_to_host_strips_url_and_port(self) -> None:
        self.assertEqual(target_to_host("https://Example.com:8443/path"), "example.com")


if __name__ == "__main__":
    unittest.main()
