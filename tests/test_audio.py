from __future__ import annotations

import os
import unittest
from argparse import Namespace
from unittest.mock import patch

from mandarin_workbook import audio


class AudioGenerationTests(unittest.TestCase):
    def test_single_lesson_audio_run_preserves_all_lessons_in_site_data(self) -> None:
        payload = {"lessons": [{"number": 1}, {"number": 24}, {"number": 25}]}
        args = Namespace(
            lessons=[25],
            sections=None,
            voices=None,
            english=False,
            limit=None,
            force=False,
        )

        with (
            patch.object(audio, "_load_env"),
            patch.object(audio, "_load_payload", return_value=payload),
            patch.object(audio, "build_site_data") as build_site_data,
            patch.object(audio, "_audio_tasks", return_value=[]) as audio_tasks,
            patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}),
        ):
            audio.generate_lesson_audio(args)

        build_site_data.assert_called_once_with(payload, lessons={1, 24, 25})
        self.assertEqual(audio_tasks.call_args.kwargs["lessons"], {25})


if __name__ == "__main__":
    unittest.main()
