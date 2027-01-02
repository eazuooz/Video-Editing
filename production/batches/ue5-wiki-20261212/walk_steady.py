"""6.4 scene 5: the play view keeps its place while the narration says that the camera does not move.

walk_frames.screen() centres a picture without a mark, so the view sat 66 pixels higher, cut the letters at the
top and dropped when the ball was marked.
"""
import walk_frames as frames

steps, times, end = frames.steps, frames.times, frames.end


def render(key, n, scene, u, src, base=None):
    assert (key, n) == ('6.4', 5)
    keep = frames.screen

    def steady(pic, focus):
        if focus or pic.size != (1920, 1080):
            return keep(pic, focus)
        return keep(pic, (0, 0, 1, 1))[0], None

    frames.screen = steady
    try:
        return frames.render(key, n, scene, u, src, base)
    finally:
        frames.screen = keep
