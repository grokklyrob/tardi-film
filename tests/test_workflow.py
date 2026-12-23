import hashlib
import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import av
import numpy as np

from tardi import audio, project, providers
from tardi.gpu import Renderer
from tardi.media import inspect
from tardi.render import compare, render

ROOT = Path(__file__).resolve().parents[1]


class TemporaryCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)


class RecipeTests(TemporaryCase):
    def setUp(self):
        super().setUp()
        self.spec = project.create(
            self.path / "study", ROOT / "examples/halation/score.wav", None, "iris"
        )

    def test_anchor(self):
        shot = {"anchor": [[0, 0.1, 0.7], [10, 0.5, 0.3]]}
        np.testing.assert_allclose(project.position(shot, 5), (0.3, 0.5))
        self.assertEqual(project.position(shot, 12), (0.5, 0.3))

    def test_local_only(self):
        for name in ["../study/music.wav", "https://example.com/a", "/etc/hosts", None]:
            with self.assertRaises(ValueError):
                project.local(self.spec.parent, name)

    def test_recipe_guardrails(self):
        original = project.read(self.spec)
        for field, value in [
            ("height", 123),
            ("fps", 0),
            ("music", "missing"),
            ("unrecognized", 1),
            ("shots", [{"frame": 3}]),
            ("shots", [{"frame": 0, "look": "typo"}]),
            ("shots", [{"frame": 0, "anchor": [[0, 0.5, 0.5], [0, 0.3, 0.2]]}]),
        ]:
            self.spec.write_text(json.dumps({**original, field: value}))
            with self.assertRaises(ValueError):
                project.read(self.spec)

    def test_analysis(self):
        pcm = np.zeros((48000, 2), np.int16)
        _, bands = audio.drive(pcm, 24)
        self.assertFalse(bands.any())
        pcm[:, 0] = np.sin(np.arange(48000) * 2 * np.pi * 60 / 48000) * 18000
        pcm[:, 1] = -pcm[:, 0]
        edges, bands = audio.drive(pcm, 24, [4])
        self.assertEqual(edges[32], 8000)
        self.assertEqual(len(edges), 192)
        self.assertGreater(bands[:, 0].mean(), 0.8)
        self.assertTrue(np.all(bands[:32, 3] == 0))
        self.assertGreater(bands[39, 3], bands[77, 3])


class FilmTests(TemporaryCase):
    def setUp(self):
        super().setUp()
        self.pcm = audio.load(ROOT / "examples/halation/score.wav")[:23877]
        with wave.open(str(self.path / "cue.wav"), "wb") as wav:
            wav.setparams((2, 2, 48000, 0, "NONE", ""))
            wav.writeframes(self.pcm.tobytes())
        self.recipe = self.path / "film.json"
        self.output = self.path / "control.mp4"

    def film(self, shots, output):
        spec = dict(
            version=1, width=130, height=160, fps=24, music="cue.wav", shots=shots
        )
        self.recipe.write_text(json.dumps(spec))
        return render(self.recipe, output)

    def test_render_import_compare(self):
        result = self.film(
            [dict(frame=0, look="iris"), dict(frame=6, look="orbit")], self.output
        )
        self.assertEqual(result["frames"], 12)
        self.assertLessEqual(abs(result["audio_samples"] - len(self.pcm)), 48)
        decoded = audio.load(self.output)[: len(self.pcm)]
        for channel in range(2):
            self.assertGreater(
                np.corrcoef(self.pcm[:, channel], decoded[:, channel])[0, 1], 0.97
            )
        original = hashlib.sha256(self.output.read_bytes()).digest()
        with self.assertRaises(ValueError):
            self.film([dict(frame=0)], self.output)
        self.assertEqual(original, hashlib.sha256(self.output.read_bytes()).digest())
        clip = dict(
            frame=0,
            look="thread",
            video="control.mp4",
            anchor=[[0, 0.3, 0.4], [9, 0.6, 0.7]],
        )
        b = self.path / "b.mp4"
        self.film([clip], b)
        result = compare(self.output, b, self.path / "pair.mp4", 3, 10)
        self.assertEqual(
            (result["width"], result["frames"], result["audio_samples"]),
            (260, 7, 14000),
        )
        with av.open(str(b)) as f:
            self.assertEqual(
                len(
                    {
                        hashlib.sha256(frame.to_ndarray().tobytes()).digest()
                        for frame in f.decode(video=0)
                    }
                ),
                12,
            )
        short = self.path / "short.mp4"
        clip["in"] = 0.25
        with self.assertRaisesRegex(ValueError, "exhausted"):
            self.film([clip], short)
        self.assertFalse(short.exists())
        self.film([{**clip, "tail": "hold"}], short)
        self.assertEqual(inspect(short)["frames"], 12)

    def test_orientation_and_bypass(self):
        g = Renderer(100, 100)
        self.addCleanup(g.close)
        rgb = np.zeros((100, 100, 3), np.uint8)
        rgb[:50, :, 0] = 255
        rgb[50:, :, 2] = 255
        args = (0.0, [0.0, 0.0, 0.0])
        anchor = (0.5, 0.5)
        out = g.draw(*args, {"mix": 0}, anchor, rgb)
        np.testing.assert_array_equal(out, rgb)
        for name in ["iris", "orbit", "thread"]:
            shot = dict(look=name)
            quiet = g.draw(*args, shot, anchor, rgb)
            loud = g.draw(0.0, [1.0, 0.0, 0.0], shot, anchor, rgb)
            self.assertGreater(np.abs(quiet.astype(float) - loud).mean(), 1.0)


class ProviderTests(TemporaryCase):
    def setUp(self):
        super().setUp()
        self.spec = ROOT / "examples/providers/fal.json"
        self.receipt = self.path / "one.receipt.json"

    @patch("tardi.providers.request")
    @patch("tardi.providers.token")
    def test_dry_run(self, token, request):
        self.assertTrue(providers.submit(self.spec)["dry_run"])
        request.assert_not_called()
        token.assert_not_called()

    @patch("tardi.providers.token", return_value="dummy")
    @patch("tardi.providers.request")
    def test_queue(self, request, token):
        request.side_effect = [
            dict(
                request_id="id",
                response_url="https://queue.fal.run/fal-ai/wan/requests/id",
            ),
            dict(status="COMPLETED"),
            dict(video=dict(url="media")),
        ]
        providers.submit(self.spec, self.receipt)
        self.assertNotIn("dummy", self.receipt.read_text())
        with self.assertRaises(FileExistsError):
            providers.submit(self.spec, self.receipt)
        self.assertEqual(providers.status(self.receipt)["output"], "media")
        self.assertEqual(
            request.call_args_list[1].args[1], "/fal-ai/wan/requests/id/status"
        )
        self.assertEqual(request.call_count, 3)

    @patch("tardi.providers.token", return_value="dummy")
    @patch("tardi.providers.request")
    def test_replicate(self, request, token):
        request.side_effect = [
            dict(id="task"),
            dict(status="succeeded", output="movie"),
        ]
        providers.submit(self.spec.with_name("replicate.json"), self.receipt)
        self.assertEqual(providers.status(self.receipt)["output"], "movie")
        self.assertEqual(
            request.call_args_list[0].args[1], "/v1/models/minimax/video-01/predictions"
        )

    @patch("tardi.providers.token", return_value="dummy")
    @patch("tardi.providers.request", side_effect=TimeoutError())
    def test_lost_response(self, request, token):
        with self.assertRaises(ValueError):
            providers.submit(self.spec, self.receipt)
        with self.assertRaises(FileExistsError):
            providers.submit(self.spec, self.receipt)
        with self.assertRaisesRegex(ValueError, "Uncertain"):
            providers.status(self.receipt)
        request.assert_called_once()
