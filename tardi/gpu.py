"""Fullscreen GL pass. The first row of both buffers is the picture's top row."""

import sys
from pathlib import Path

import moderngl as gl
import numpy as np

FRAGMENT = Path(__file__).with_name("halation.glsl")
VERTEX = """#version 330
void main() {
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  gl_Position = vec4(p * 2.0 - 1.0, 0., 1.);
}"""
LOOKS = ["plate", "iris", "thread", "orbit"]


class Renderer:
    def __init__(self, w, h):
        self.w, self.h = w, h
        opts = dict(backend="egl") if sys.platform.startswith("linux") else {}
        try:
            self.ctx = gl.create_standalone_context(require=330, **opts)
        except Exception as exc:
            raise RuntimeError(
                "Cannot initialize desktop OpenGL 3.3. Check the driver or Mesa/EGL setup in README.md."
            ) from exc
        self.program = self.ctx.program(
            vertex_shader=VERTEX,
            fragment_shader="#version 330\n" + FRAGMENT.read_text(encoding="utf-8"),
        )
        self.triangle = self.ctx.vertex_array(self.program, [])
        self.fb = self.ctx.simple_framebuffer((w, h), components=4)
        self.fb.use()
        self.program["resolution"] = (w, h)
        self.tex = self.ctx.texture((1, 1), 3, b"\0\0\0")
        self.tex.use()

    def draw(self, seconds, bands, shot, anchor, image=None):
        if image is not None:
            size = image.shape[1], image.shape[0]
            if self.tex.size != size:
                self.tex.release()
                self.tex = self.ctx.texture(size, 3)
                self.tex.repeat_x = self.tex.repeat_y = False
            self.tex.write(np.ascontiguousarray(image))
            self.tex.use()
        p = self.program
        p["sourceSize"] = self.tex.size if image is not None else (0, 0)
        p["clockTime"] = seconds
        p["sound"] = tuple(bands)
        p["anchor"] = anchor
        p["form"] = LOOKS.index(shot.get("look", "iris"))
        p["tint"] = tuple(
            v / 255 for v in bytes.fromhex(shot.get("color", "#ffca82")[1:])
        )
        p["scale"] = shot.get("size", 1.0)
        p["gain"] = shot.get("gain", 1.0)
        p["strength"] = shot.get("mix", 1.0)
        self.triangle.render(vertices=3)
        return np.frombuffer(self.fb.read(components=3, alignment=1), np.uint8).reshape(
            self.h, self.w, 3
        )

    def close(self):
        for obj in (self.tex, self.triangle, self.fb, self.program, self.ctx):
            obj.release()
