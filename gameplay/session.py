from dataclasses import dataclass
from enum import Enum


class GameState(Enum):

    MENU = "menu"
    COUNTDOWN = "countdown"
    PLAYING = "playing"
    PAUSED = "paused"
    RESULTS = "results"


@dataclass(frozen=True)
class Difficulty:

    name: str
    duration: float
    target_lifetime: float
    spawn_delay: float
    aim_strength: float
    aim_angle: float
    fist_radius: float


DIFFICULTIES = {

    "easy": Difficulty(
        "Easy",
        60.0,
        10.0,
        0.65,
        0.90,
        55.0,
        0.26
    ),

    "medium": Difficulty(
        "Medium",
        60.0,
        7.0,
        0.50,
        0.80,
        40.0,
        0.22
    ),

    "hard": Difficulty(
        "Hard",
        60.0,
        4.0,
        0.30,
        0.40,
        25.0,
        0.17
    )
}


class GameSession:

    def __init__(self):

        self.state = GameState.MENU

        self.difficulty = DIFFICULTIES["medium"]

        self.practice = False

        self.remaining = 60.0

        self.countdown = 3.0

    def prepare(self, difficulty, practice=False):

        self.difficulty = DIFFICULTIES[difficulty]

        self.practice = practice

        self.remaining = self.difficulty.duration

        self.countdown = 3.0

        self.state = GameState.COUNTDOWN

    def update_countdown(self, dt):

        self.countdown = max(
            0.0,
            self.countdown - dt
        )

        return self.countdown <= 0

    def start(self):

        self.state = GameState.PLAYING

    def update(self, dt):

        if self.state != GameState.PLAYING:

            return False

        if self.practice:

            return False

        self.remaining = max(
            0.0,
            self.remaining - dt
        )

        return self.remaining <= 0

    def pause(self):

        if self.state == GameState.PLAYING:

            self.state = GameState.PAUSED

    def resume(self):

        if self.state == GameState.PAUSED:

            self.state = GameState.PLAYING

    def finish(self):

        self.state = GameState.RESULTS

    def return_to_menu(self):

        self.state = GameState.MENU

    @staticmethod
    def get_rank(score, accuracy, hits):

        if (
            score >= 800
            and accuracy >= 85
            and hits >= 25
        ):
            return "S"

        if (
            score >= 500
            and accuracy >= 70
            and hits >= 15
        ):
            return "A"

        if score >= 250 and accuracy >= 50:
            return "B"

        if score >= 100:
            return "C"

        return "D"
