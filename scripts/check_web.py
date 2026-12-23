"""Local UI integration test. Run after the demo with uv run --with playwright python scripts/check_web.py."""

import json
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from tardi.render import render


def run():
    root = Path(__file__).resolve().parents[1]
    with sync_playwright() as pw, TemporaryDirectory() as tmp:
        folder = Path(tmp)
        browser = pw.chromium.launch(
            channel=os.getenv("CHROME_CHANNEL", "chrome"),
            headless=True,
            args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
        )
        page = browser.new_page(viewport={"width": 1280, "height": 850})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        requests = []
        page.on("request", lambda req: requests.append(req.url))
        page.goto((root / "web/index.html").as_uri())
        page.wait_for_function("document.querySelector('#track').readyState >= 2")
        assert not page.is_visible("#notice"), page.inner_text("#notice")
        page.click('[data-look="orbit"]')
        page.click("#play")
        page.wait_for_function("document.querySelector('#track').currentTime > .3")
        page.click("#play")
        page.set_input_files("#picture", str(root / "work/halation.mp4"))
        page.set_input_files("#music", str(root / "examples/halation/score.wav"))
        page.wait_for_function(
            "document.querySelector('#musicName').textContent === 'score.wav' && document.querySelector('#take').readyState>=2"
        )
        page.locator("#seek").evaluate(
            "(e)=>{e.value='1.25';e.dispatchEvent(new Event('input'))}"
        )
        page.locator("#film").click(position={"x": 60, "y": 150}, modifiers=["Shift"])
        with page.expect_download() as d:
            page.click("#save")
        d.value.save_as(folder / "film.json")
        spec = json.loads((folder / "film.json").read_text())
        shot = spec["shots"][0]
        assert (
            shot["look"] == "orbit"
            and shot["anchor"][-1][0] == 30
            and shot["video"] == "halation.mp4"
        )
        with page.expect_download() as still:
            page.click("#still")
        assert still.value.path().stat().st_size > 10000
        for width, height in ((390, 844), (900, 720), (1440, 900)):
            page.set_viewport_size(dict(width=width, height=height))
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        assert all(url.startswith(("file:", "blob:", "data:")) for url in requests), (
            requests
        )
        browser.close()
        shutil.copyfile(root / "work/halation.mp4", folder / "halation.mp4")
        shutil.copyfile(root / "examples/halation/score.wav", folder / "score.wav")
        print(render(folder / "film.json", folder / "preview.mp4"))


if __name__ == "__main__":
    run()
