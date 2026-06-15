from __future__ import annotations

import unittest

from multiRecon.tools.dns.dns_tool import _find_mail_misconfigs, _mail_config_from_records


class DnsToolTests(unittest.TestCase):
    def test_mail_config_from_records(self) -> None:
        records = {
            "MX": ["10 mail.example.com."],
            "TXT": ["v=spf1 include:_spf.example.com -all"],
            "DMARC": ["v=DMARC1; p=reject"],
        }

        self.assertEqual(
            _mail_config_from_records(records),
            {
                "mx": ["10 mail.example.com."],
                "spf": ["v=spf1 include:_spf.example.com -all"],
                "dmarc": ["v=DMARC1; p=reject"],
            },
        )

    def test_mail_misconfigs_require_full_records(self) -> None:
        self.assertEqual(
            _find_mail_misconfigs({"A": ["192.0.2.10"]}),
            [
                "No MX records were observed.",
                "No SPF TXT record was observed.",
                "No DMARC TXT record was observed.",
            ],
        )


if __name__ == "__main__":
    unittest.main()
