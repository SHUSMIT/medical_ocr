import json
import unittest
from unittest.mock import patch, AsyncMock
import httpx
from fastapi.testclient import TestClient
import main
from services import gemini_reader as g


def result(text, finish="STOP"):
    data = dict(text=text, document_type="prescription", uncertain_fragments=[])
    return {
        "candidates": [
            dict(finishReason=finish, content={"parts": [{"text": json.dumps(data)}]})
        ]
    }


class Integration(unittest.TestCase):
    def test_rejects_incomplete_response(self):
        for obj in [
            result("short", "MAX_TOKENS"),
            result("   "),
            result("unsafe", "SAFETY"),
        ]:
            with self.assertRaises(ValueError):
                g.parse(obj)

    def test_comparison(self):
        api = TestClient(main.app)
        with (
            patch.object(
                main.client,
                "extract_document",
                AsyncMock(return_value=("Example 44", {})),
            ),
            patch.object(
                g, "read", AsyncMock(return_value=g.parse(result("Example 4u")))
            ),
        ):
            x = api.post("/api/read", files={"file": ("x.png", b"\x89PNGtest")}).json()
            self.assertEqual(x["text"], "Example 4u")
            self.assertEqual(x["matches"], ["Example"])
            self.assertEqual(x["alternate"], "Example 44")
            self.assertTrue(x["uncertain"])

    def test_no_secondary(self):
        with (
            patch.object(
                main.client,
                "extract_document",
                AsyncMock(return_value=("Original", {})),
            ),
            patch.object(g, "read", AsyncMock(return_value=None)),
            patch.object(main.handwriting, "transcribe", AsyncMock(return_value="")),
        ):
            x = (
                TestClient(main.app)
                .post("/api/read", files={"file": ("x.png", b"\x89PNGtest")})
                .json()
            )
            self.assertEqual(x["text"], "Original")
            self.assertTrue(x["single"])


class Quota(unittest.IsolatedAsyncioTestCase):
    async def test_throttle(self):
        with (
            patch.dict(g.os.environ, {"GEMINI_API_KEY": "test"}),
            patch.object(g, "_next", 0),
            patch.object(
                httpx.AsyncClient,
                "post",
                AsyncMock(
                    return_value=httpx.Response(
                        429,
                        headers={"Retry-After": "90"},
                        json={"error": {"details": [{"retryDelay": "37996s"}]}},
                    )
                ),
            ) as send,
        ):
            for _ in range(2):
                self.assertIsNone(await g.read(b"sample", "pdf"))
            self.assertEqual(send.await_count, 1)
            self.assertGreater(g._next - g.time.monotonic(), 37995)
            self.assertIn(
                "responseJsonSchema", send.call_args.kwargs["json"]["generationConfig"]
            )

    async def test_minute_retry(self):
        with (
            patch.dict(g.os.environ, {"GEMINI_API_KEY": "test"}),
            patch.object(g, "_next", 0),
            patch.object(g.asyncio, "sleep", AsyncMock()) as pause,
            patch.object(
                g,
                "_request",
                AsyncMock(side_effect=[g.RateLimit(32), g.parse(result("Example 4u"))]),
            ) as send,
        ):
            self.assertEqual((await g.read(b"scan", "png")).text, "Example 4u")
            self.assertEqual(send.await_count, 2)
            self.assertGreater(pause.await_args.args[0], 31)


class LabRows(unittest.TestCase):
    def test_reordered_columns(self):
        rows = list(
            main.table_results(
                "Test | Value | Flag | Unit | Reference | Method\nAlpha | 8.2 | H | mg/dL | 4-6 | X\nBeta | 6 | | g | 5-7 | Y"
            )
        )
        self.assertEqual([r["value"] for r in rows], ["8.2 H mg/dL", "6 g"])
        self.assertEqual(rows[1]["interval"], "5-7")

    def test_ignore_non_result(self):
        self.assertEqual(list(main.table_results("Age | 52 | M | 12/10/2024")), [])


class UnitReadings(unittest.TestCase):
    def test_unit_expansion(self):
        self.assertEqual(main.spoken_text("6U", "en-IN").strip(), "6 units")
        self.assertEqual(
            main.expand_units("1u, 6 U, 64, 6 U/L"), "1 unit, 6 units, 64, 6 U/L"
        )
        self.assertEqual(
            main.matching_dose_lines("Humalog 6U", "Humalog 6 U"), "Humalog 6 units"
        )
        self.assertFalse(
            main.uncertain_order(main.Request(text="Humalog 6 units", language="en-IN"))
        )

    def test_disagreement(self):
        self.assertEqual(
            main.matching_dose_lines("Humalog 6U", "Humalog 64"), "Humalog 6U"
        )
        self.assertEqual(
            main.matching_dose_lines("Humalog 6U", "Lantus 6U"), "Humalog 6U"
        )
