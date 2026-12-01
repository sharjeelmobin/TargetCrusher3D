import json

from pathlib import Path

from core.paths import data_path


HIGH_SCORE_PATH = data_path(
    "highscores.json"
)


class ScoringSystem:

    def __init__(self):

        self.high_score = self.load_high_score()

        self.combo_timeout = 2.5

        self.reset()

    # ==============================================
    # RESET CURRENT GAME
    # ==============================================

    def reset(self):

        self.score = 0

        self.attempts = 0

        self.hits = 0

        self.combo = 0

        self.best_combo = 0

        self.combo_timer = 0.0

        self.pending = {
            "left": False,
            "right": False
        }

        self.successful = {
            "left": False,
            "right": False
        }

    # ==============================================
    # LOAD SAVED HIGH SCORE
    # ==============================================

    def load_high_score(self):

        try:

            if HIGH_SCORE_PATH.is_file():

                with open(
                    HIGH_SCORE_PATH,
                    "r",
                    encoding="utf-8"
                ) as file:

                    data = json.load(file)

                return max(
                    0,
                    int(data.get("high_score", 0))
                )

        except (OSError, ValueError, TypeError):

            pass

        return 0

    # ==============================================
    # SAVE HIGH SCORE
    # ==============================================

    def save_high_score(self):

        try:

            HIGH_SCORE_PATH.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            with open(
                HIGH_SCORE_PATH,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    {
                        "high_score": self.high_score
                    },
                    file,
                    indent=4
                )

        except OSError as error:

            print(
                "[SCORE] Unable to save high score:",
                error
            )

    # ==============================================
    # RECORD A PUNCH ATTEMPT
    # ==============================================

    def register_punch(self, side):

        if self.pending[side]:

            self.end_punch(side)

        self.attempts += 1

        self.pending[side] = True

        self.successful[side] = False

    # ==============================================
    # COMBO MULTIPLIER
    # ==============================================

    def get_multiplier(self):

        if self.combo >= 10:

            return 3.0

        if self.combo >= 6:

            return 2.0

        if self.combo >= 3:

            return 1.5

        return 1.0

    # ==============================================
    # RECORD SUCCESSFUL HIT
    # ==============================================

    def register_hit(self, side, base_points):

        if not self.pending[side]:

            return 0

        if self.successful[side]:

            return 0

        self.successful[side] = True

        self.hits += 1

        self.combo += 1

        self.combo_timer = self.combo_timeout

        self.best_combo = max(
            self.best_combo,
            self.combo
        )

        multiplier = self.get_multiplier()

        awarded = int(
            base_points * multiplier
        )

        self.score += awarded

        if self.score > self.high_score:

            self.high_score = self.score

            self.save_high_score()

        return awarded

    # ==============================================
    # FINISH A PUNCH
    # ==============================================

    def end_punch(self, side):

        if not self.pending[side]:

            return

        if not self.successful[side]:

            self.combo = 0

            self.combo_timer = 0.0

        self.pending[side] = False

        self.successful[side] = False

    # ==============================================
    # ACCURACY PERCENTAGE
    # ==============================================

    def get_accuracy(self):

        if self.attempts == 0:

            return 0.0

        return (
            self.hits / self.attempts
        ) * 100.0

    # ==============================================
    # COMBO COUNTDOWN
    # ==============================================

    def update(self, dt):

        if self.combo_timer > 0:

            self.combo_timer = max(
                0.0,
                self.combo_timer - dt
            )

            if self.combo_timer == 0:

                self.combo = 0
