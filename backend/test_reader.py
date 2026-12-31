import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
import httpx
import main


class Reader(unittest.TestCase):
    def setUp(self):
        scan = patch("services.gemini_reader.read", AsyncMock(return_value=None))
        scan.start()
        self.addCleanup(scan.stop)
        self.api = TestClient(main.app)

    def test_file_signature(self):
        self.assertEqual(
            self.api.post("/api/read", files={"file": ("x.pdf", b"bad")}).status_code,
            415,
        )

    def test_table(self):
        raw = "<table><tr><td>A</td><td>0.25</td></tr><tr><td>B</td><td>50</td></tr></table>"
        with patch.object(
            main.client, "extract_document", AsyncMock(return_value=(raw, {}))
        ):
            data = self.api.post(
                "/api/read", files={"file": ("x.pdf", b"%PDF-test")}
            ).json()
        self.assertEqual(data["text"].splitlines()[0].strip(), "A | 0.25 |")
        self.assertIn("B | 50", data["text"])

    def test_input(self):
        for params in [{"age": -1}, {"age": 121}, {"language": "fake"}]:
            body = {"language": "en-IN", "text": "test", **params}
            self.assertEqual(self.api.post("/api/help", json=body).status_code, 422)

    def test_suppress_unmatched(self):
        response = httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": '{"answer":"Review","items":[{"source":"A 10","meaning":"one"},{"source":"A 1","meaning":"two"}]}'
                        }
                    }
                ]
            },
        )
        with (
            patch.dict("os.environ", {"GROQ_API_KEY": "test"}),
            patch("main.httpx.AsyncClient.post", AsyncMock(return_value=response)),
        ):
            result = self.api.post(
                "/api/help", json={"text": "A 10", "language": "en-IN"}
            ).json()
        self.assertTrue(result["omitted"])
        self.assertEqual(len(result["items"]), 1)


class Safeguards(unittest.TestCase):
    def test_unsupported_number(self):
        self.assertFalse(main.valid_output({"answer": "HbA1c 4.85.7%"}, "4.8-5.7%"))
        self.assertFalse(
            main.valid_output({"answer": "Your glucose is 90120."}, "90 - 120")
        )
        self.assertTrue(
            main.valid_output(
                {"answer": "The printed range is 4.8 to 5.7."}, "4.8-5.7%"
            )
        )

    def test_spoken_units(self):
        self.assertIn("grams per deciliter", main.spoken_text("13.5 g/dL", "en-IN"))
        self.assertNotIn(" to ", main.spoken_text("1-0-1", "en-IN"))

    def test_educational_illustration(self):
        cleaned, leaflet = main.educational_text(
            "The image shows a reading of 190.\nHIGH BLOOD SUGAR\nThe image is a cartoon illustration of a person."
        )
        self.assertTrue(leaflet)
        self.assertNotIn("190", cleaned)
        self.assertIn("HIGH BLOOD SUGAR", cleaned)

    def test_uncertain_order(self):
        for text in ["Humalog 44/2u/6u", "Lantus 14U", "insulin [unclear]"]:
            self.assertTrue(
                main.uncertain_order(main.Request(text=text, language="en-IN"))
            )
        self.assertFalse(
            main.uncertain_order(
                main.Request(text="Hemoglobin 13.5 g/dL", language="en-IN")
            )
        )

    def test_flagged_dose_withheld(self):
        import json

        def upstream(answer):
            return httpx.Response(
                200,
                json={
                    "choices": [
                        {
                            "message": {
                                "content": json.dumps({"answer": answer, "items": []})
                            }
                        }
                    ]
                },
            )

        send = AsyncMock(
            side_effect=[
                upstream("Use 44 units"),
                upstream("Verify with the pharmacist."),
            ]
        )
        with (
            patch("main.httpx.AsyncClient.post", send),
            patch.dict("os.environ", {"GROQ_API_KEY": "test"}),
        ):
            response = TestClient(main.app).post(
                "/api/help",
                json={
                    "text": "Unreadable medicine 44",
                    "language": "en-IN",
                    "uncertain_dose": True,
                },
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["items"], [])
        self.assertTrue(response.json()["uncertain"])
        self.assertNotIn("44", response.text)
        self.assertNotIn("44", send.call_args.kwargs["json"]["messages"][1]["content"])
        self.assertEqual(send.await_count, 2)


if __name__ == "__main__":
    unittest.main()
