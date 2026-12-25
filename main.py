"""Simple Bouncing Ball game built with Kivy for Android and desktop."""

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import NumericProperty, StringProperty
from kivy.storage.jsonstore import JsonStore
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget
import random


class BallWidget(Widget):
    """Bouncing ball with simple velocity and wall collision."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        diameter = dp(28)
        self.size = (diameter, diameter)
        self.vx = dp(240)
        self.vy = dp(320)
        with self.canvas:
            Color(1.0, 0.42, 0.25, 1)
            self._circle = Ellipse(pos=self.pos, size=self.size)
        self.bind(pos=self._sync_graphics, size=self._sync_graphics)

    def _sync_graphics(self, *_args):
        self._circle.pos = self.pos
        self._circle.size = self.size


class PaddleWidget(Widget):
    """Player-controlled paddle at the bottom of the screen."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (dp(120), dp(18))
        with self.canvas:
            Color(0.22, 0.78, 0.98, 1)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(9)])
        self.bind(pos=self._sync_graphics, size=self._sync_graphics)

    def _sync_graphics(self, *_args):
        self._rect.pos = self.pos
        self._rect.size = self.size


class GameCanvas(FloatLayout):
    """Main game area handling physics, touch input, scoring, and overlays."""

    score = NumericProperty(0)
    high_score = NumericProperty(0)
    lives = NumericProperty(3)
    state_text = StringProperty("TAP PLAY TO START")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.store = JsonStore("bouncing_ball_scores.json")
        if self.store.exists("best"):
            self.high_score = int(self.store.get("best").get("score", 0))

        self.running = False
        self.game_over = False
        self.speed_multiplier = 1.0
        self.keys_down = set()

        with self.canvas.before:
            Color(0.06, 0.08, 0.14, 1)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size)
            Color(0.14, 0.18, 0.28, 1)
            self._border = Line(rectangle=(self.x, self.y, self.width, self.height), width=1.5)
        self.bind(pos=self._sync_bg, size=self._sync_bg)

        self.ball = BallWidget()
        self.paddle = PaddleWidget()
        self.add_widget(self.ball)
        self.add_widget(self.paddle)

        # HUD
        hud = BoxLayout(
            orientation="horizontal",
            size_hint=(1, None),
            height=dp(52),
            pos_hint={"top": 1},
            padding=[dp(16), dp(8)],
            spacing=dp(8),
        )
        self.score_label = Label(
            text="Score: 0",
            font_size=sp(18),
            bold=True,
            color=(1, 1, 1, 1),
            halign="left",
            valign="middle",
        )
        self.score_label.bind(size=self._update_label_align)

        self.best_label = Label(
            text=f"Best: {self.high_score}",
            font_size=sp(16),
            color=(0.75, 0.85, 1, 1),
            halign="center",
            valign="middle",
        )
        self.best_label.bind(size=self._update_label_align)

        self.lives_label = Label(
            text="Lives: 3",
            font_size=sp(18),
            bold=True,
            color=(1, 0.55, 0.45, 1),
            halign="right",
            valign="middle",
        )
        self.lives_label.bind(size=self._update_label_align)

        hud.add_widget(self.score_label)
        hud.add_widget(self.best_label)
        hud.add_widget(self.lives_label)
        self.add_widget(hud)

        # Overlay panel for start / game over
        self.overlay = BoxLayout(
            orientation="vertical",
            size_hint=(0.8, None),
            height=dp(200),
            pos_hint={"center_x": 0.5, "center_y": 0.55},
            spacing=dp(16),
        )
        self.title_label = Label(
            text="BOUNCEPULSE",
            font_size=sp(30),
            bold=True,
            color=(1, 1, 1, 1),
        )
        self.status_label = Label(
            text="Drag left or right to keep the ball in play!",
            font_size=sp(15),
            color=(0.8, 0.85, 0.95, 1),
            halign="center",
        )
        self.play_button = Button(
            text="PLAY",
            size_hint=(0.6, None),
            height=dp(52),
            pos_hint={"center_x": 0.5},
            font_size=sp(20),
            bold=True,
            background_normal="",
            background_color=(0.22, 0.78, 0.98, 1),
            color=(0.05, 0.08, 0.14, 1),
        )
        self.play_button.bind(on_release=self.start_game)

        self.overlay.add_widget(self.title_label)
        self.overlay.add_widget(self.status_label)
        self.overlay.add_widget(self.play_button)
        self.add_widget(self.overlay)

        Clock.schedule_once(lambda _dt: self._reset_positions(), 0)
        Clock.schedule_interval(self.update, 1.0 / 60.0)
        Window.bind(on_key_down=self._on_key_down, on_key_up=self._on_key_up)

    def _update_label_align(self, label, _size):
        label.text_size = label.size

    def _sync_bg(self, *_args):
        self._bg.pos = self.pos
        self._bg.size = self.size
        self._border.rectangle = (self.x + 2, self.y + 2, max(0, self.width - 4), max(0, self.height - 4))
        self._clamp_paddle()

    def _clamp_paddle(self):
        self.paddle.x = max(self.x, min(self.paddle.x, self.right - self.paddle.width))
        self.paddle.y = self.y + dp(48)

    def _reset_positions(self):
        self.paddle.center_x = self.center_x
        self.paddle.y = self.y + dp(48)
        self.ball.center_x = self.center_x
        self.ball.y = self.paddle.top + dp(20)
        direction = random.choice([-1, 1])
        self.ball.vx = direction * dp(230) * self.speed_multiplier
        self.ball.vy = dp(310) * self.speed_multiplier

    def _update_hud(self):
        self.score_label.text = f"Score: {self.score}"
        self.best_label.text = f"Best: {self.high_score}"
        self.lives_label.text = f"Lives: {self.lives}"

    def _save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            self.store.put("best", score=self.high_score)

    def start_game(self, *_args):
        self.score = 0
        self.lives = 3
        self.speed_multiplier = 1.0
        self.game_over = False
        self.running = True
        self.overlay.opacity = 0
        self.overlay.disabled = True
        self._reset_positions()
        self._update_hud()

    def _show_game_over(self):
        self.running = False
        self.game_over = True
        self._save_high_score()
        self._update_hud()
        self.title_label.text = "GAME OVER"
        self.status_label.text = f"Score: {self.score}  |  Best: {self.high_score}"
        self.play_button.text = "PLAY AGAIN"
        self.overlay.opacity = 1
        self.overlay.disabled = False

    def _on_key_down(self, _window, key, *_args):
        self.keys_down.add(key)

    def _on_key_up(self, _window, key, *_args):
        self.keys_down.discard(key)

    def on_touch_down(self, touch):
        if self.running:
            self.paddle.center_x = touch.x
            self._clamp_paddle()
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if self.running:
            self.paddle.center_x = touch.x
            self._clamp_paddle()
            return True
        return super().on_touch_move(touch)

    def update(self, dt):
        if not self.running:
            return

        # Desktop keyboard support (left = 276, right = 275)
        paddle_speed = dp(460)
        if 276 in self.keys_down:
            self.paddle.x -= paddle_speed * dt
        if 275 in self.keys_down:
            self.paddle.x += paddle_speed * dt
        self._clamp_paddle()

        # Move ball
        self.ball.x += self.ball.vx * dt
        self.ball.y += self.ball.vy * dt

        # Wall collisions
        if self.ball.x <= self.x:
            self.ball.x = self.x
            self.ball.vx = abs(self.ball.vx)
        elif self.ball.right >= self.right:
            self.ball.right = self.right
            self.ball.vx = -abs(self.ball.vx)

        top_limit = self.top - dp(52)
        if self.ball.top >= top_limit:
            self.ball.top = top_limit
            self.ball.vy = -abs(self.ball.vy)

        # Paddle collision
        if (
            self.ball.vy < 0
            and self.ball.collide_widget(self.paddle)
            and self.ball.y >= self.paddle.y
        ):
            self.ball.y = self.paddle.top
            offset = (self.ball.center_x - self.paddle.center_x) / (self.paddle.width / 2.0)
            offset = max(-1.0, min(1.0, offset))
            self.speed_multiplier = min(2.0, self.speed_multiplier + 0.04)
            base_speed = dp(340) * self.speed_multiplier
            self.ball.vx = offset * base_speed * 0.9
            self.ball.vy = max(dp(260), abs(base_speed))
            self.score += 1
            if self.score > self.high_score:
                self.high_score = self.score
            self._update_hud()

        # Missed the paddle
        if self.ball.top < self.y:
            self.lives -= 1
            if self.lives <= 0:
                self._show_game_over()
            else:
                self.speed_multiplier = max(1.0, self.speed_multiplier * 0.92)
                self._reset_positions()
                self._update_hud()


class BouncingBallApp(App):
    title = "BouncePulse"

    def build(self):
        Window.size = (400, 720)
        return GameCanvas()


if __name__ == "__main__":
    BouncingBallApp().run()
