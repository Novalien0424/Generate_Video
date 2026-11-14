from manim import Circle, Create, Dot, MoveAlongPath, Scene, Text, UP, linear


class Smoke(Scene):
    def construct(self):
        self.camera.background_color = "#101b29"
        title = Text("Manim / local render", font_size=30, color="#F3F5EF").shift(UP * 2)
        orbit = Circle(radius=1.2, color="#7CE6CF")
        marker = Dot(orbit.point_from_proportion(0), color="#FFA16B")
        self.add(title)
        self.play(Create(orbit), run_time=0.5)
        self.add(marker)
        self.play(MoveAlongPath(marker, orbit), run_time=1.5, rate_func=linear)
