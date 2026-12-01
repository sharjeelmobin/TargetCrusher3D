import math
import time

from direct.gui.OnscreenText import OnscreenText

from panda3d.core import TextNode

from core.application import TargetCrusherApp

from gameplay.session import (
    GameSession,
    GameState
)

from ui.arcade_menu import ArcadeMenu


class ArcadeApplication(TargetCrusherApp):

    def __init__(self):

        # Initialize the existing game.
        super().__init__()

        # Initialize the arcade state system.
        self.session = GameSession()

        self.arcade_menu = ArcadeMenu(self)

        self.session_control = "keyboard"

        self.session_difficulty = "medium"

        self.session_practice = False

        self.configured_targets = set()

        self.last_update_time = time.perf_counter()

        self.camera_wait = False

        self.camera_wait_started = 0.0

        # Create new arcade interface.
        self.create_arcade_interface()

        # Replace the original gameplay shortcuts.
        self.setup_arcade_controls()

        self.return_to_menu()

        print(
            "[ARCADE] Game session system initialized."
        )

    # ==============================================
    # ARCADE HUD
    # ==============================================

    def create_arcade_interface(self):

        self.timer_text = self.add_text(
            text="01:00",
            pos=(0, 0.68),
            scale=0.095,
            fg=(0.02, 0.85, 1, 1),
            shadow=(0, 0, 0, 0.8),
            mayChange=True
        )

        self.impact_text.setPos(0, 0.51)

        self.difficulty_text = self.add_text(
            text="MEDIUM",
            pos=(0, 0.58),
            scale=0.030,
            fg=(0.90, 0.95, 1.0, 1),
            mayChange=True
        )

        self.countdown_text = OnscreenText(
            text="3",
            pos=(0, -0.04),
            scale=0.42,
            fg=(0.02, 0.85, 1.0, 1),
            shadow=(0, 0, 0, 0.9),
            mayChange=True
        )

        self.countdown_text.setBin(
            "fixed",
            150
        )

        self.countdown_text.hide()

        self.go_timer = 0.0

    # ==============================================
    # ARCADE CONTROLS
    # ==============================================

    def setup_arcade_controls(self):

        for event in (
            "escape",
            "space",
            "g",
            "n",
            "m",
            "h"
        ):

            self.ignore(event)

        self.accept(
            "escape",
            self.handle_escape
        )

        self.accept(
            "space",
            self.handle_pause
        )

        self.accept(
            "g",
            self.handle_practice
        )

        self.accept(
            "n",
            self.handle_restart
        )

        self.accept(
            "m",
            self.handle_control_switch
        )

        self.accept(
            "h",
            self.handle_hud
        )

    # ==============================================
    # SHOW OR HIDE GAMEPLAY HUD
    # ==============================================

    def set_gameplay_hud(self, visible):

        self.interface_visible = visible

        for item in self.hud_elements:

            if visible:
                item.show()
            else:
                item.hide()

        self.sync_preview_visibility()

    # ==============================================
    # MENU CAMERA
    # ==============================================

    def set_menu_camera(self):

        self.arena_camera.target_distance = 8.2

        self.arena_camera.target_elevation = 13.0

        self.arena_camera.target_angle = -22.0

        self.arena_camera.target.setZ(2.4)

    # ==============================================
    # CONTROL MODE HANDLING
    # ==============================================

    def activate_control_mode(self, control):

        desired_motion = control == "webcam"

        if desired_motion != self.motion_mode:

            self.simulation_paused = False

            super().toggle_motion_mode()

        return self.motion_mode == desired_motion

    # ==============================================
    # APPLY DIFFICULTY CONFIGURATION
    # ==============================================

    def apply_difficulty(self):

        config = self.session.difficulty

        self.target_manager.spawn_delay = (
            config.spawn_delay
        )

        self.collision_detector.fist_radius = (
            config.fist_radius
        )

        self.aim_assist_strength = (
            config.aim_strength
        )

        self.aim_assist_angle = (
            config.aim_angle
        )

        self.difficulty_text.setText(
            config.name.upper()
        )

    # ==============================================
    # CONFIGURE NEWLY SPAWNED TARGETS
    # ==============================================

    def update_target_difficulty(self):

        active_ids = set()

        for target in self.target_manager.targets:

            active_ids.add(target.target_id)

            if target.target_id in (
                self.configured_targets
            ):

                continue

            target.lifetime = (
                self.session.difficulty.target_lifetime
            )

            if target.kind == "special":

                target.lifetime *= 0.80

            elif target.kind == "power":

                target.lifetime *= 0.90

            self.configured_targets.add(
                target.target_id
            )

        self.configured_targets.intersection_update(
            active_ids
        )

    # ==============================================
    # PREPARE A NEW SESSION
    # ==============================================

    def begin_session(
        self,
        difficulty="medium",
        practice=False,
        control="keyboard"
    ):

        self.simulation_paused = False

        if self.practice_active:

            super().stop_practice()

        self.session_difficulty = difficulty

        self.session_practice = practice

        self.session_control = control

        self.scoring.reset()

        self.update_score_interface()

        self.configured_targets.clear()

        self.session.prepare(
            difficulty,
            practice
        )

        self.apply_difficulty()

        self.arcade_menu.hide()

        self.set_gameplay_hud(True)

        self.simulation_paused = True

        self.camera_wait = True

        self.camera_wait_started = (
            time.perf_counter()
        )

        self.countdown_text.setScale(0.065)

        self.countdown_text.setText(
            "PREPARING..."
        )

        self.countdown_text.show()

        self.status_text.setText(
            "GET READY"
        )

        self.timer_text.setText(
            "PRACTICE" if practice else "01:00"
        )

        self.arena_camera.target_distance = 9.0

        self.arena_camera.target_elevation = 15.0

        self.arena_camera.target_angle = 32.0

        self.arena_camera.target.setZ(2.35)

        print(
            f"[ARCADE] Preparing "
            f"{difficulty.upper()} session"
            f" | Mode: {control.upper()}"
        )

    # ==============================================
    # WAIT FOR SELECTED CONTROL MODE
    # ==============================================

    def prepare_controls(self):

        if not self.camera_wait:

            return True

        success = self.activate_control_mode(
            self.session_control
        )

        self.simulation_paused = True

        if success:

            if self.session_control == "webcam":

                snapshot = (
                    self.pose_detector.get_snapshot()
                )

                if not snapshot.tracking:

                    self.countdown_text.setText(
                        "STEP INTO CAMERA VIEW"
                    )

                    elapsed = (
                        time.perf_counter()
                        - self.camera_wait_started
                    )

                    if elapsed > 20.0:

                        self.return_to_menu()

                        print(
                            "[ARCADE] Camera tracking timeout."
                        )

                    return False

            self.camera_wait = False

            self.countdown_text.setScale(0.42)

            return True

        elapsed = (
            time.perf_counter()
            - self.camera_wait_started
        )

        if elapsed > 5.0:

            self.return_to_menu()

            print(
                "[ARCADE] Unable to initialize controls."
            )

        return False

    # ==============================================
    # COUNTDOWN UPDATE
    # ==============================================

    def update_countdown(self, dt):

        if not self.prepare_controls():

            return

        complete = (
            self.session.update_countdown(dt)
        )

        if complete:

            self.start_arcade_game()

            return

        number = max(
            1,
            math.ceil(self.session.countdown)
        )

        fraction = (
            self.session.countdown
            - math.floor(self.session.countdown)
        )

        scale = 0.32 + fraction * 0.12

        self.countdown_text.setScale(scale)

        self.countdown_text.setText(
            str(number)
        )

    # ==============================================
    # START ACTIVE GAMEPLAY
    # ==============================================

    def start_arcade_game(self):

        self.simulation_paused = False

        self.arena.animation_enabled = True

        self.robot_animator.enabled = (
            not self.motion_mode
        )

        super().start_practice()

        self.apply_difficulty()

        self.update_target_difficulty()

        self.session.start()

        self.countdown_text.setScale(0.23)

        self.countdown_text.setText("GO!")

        self.countdown_text.show()

        self.go_timer = 0.55

        self.status_text.setText(
            "TARGET PRACTICE"
            if self.session.practice
            else "ARCADE SESSION ACTIVE"
        )

        print("[ARCADE] Session started.")

    # ==============================================
    # UPDATE THE GAME TIMER
    # ==============================================

    def update_timer(self):

        if self.session.practice:

            self.timer_text.setText("PRACTICE")

            self.timer_text.setScale(0.055)

            return

        self.timer_text.setScale(0.095)

        remaining = math.ceil(
            self.session.remaining
        )

        minutes = remaining // 60

        seconds = remaining % 60

        self.set_text(
            self.timer_text,
            f"{minutes:02d}:{seconds:02d}"
        )

        if remaining <= 10:

            self.timer_text.setFg(
                (1.0, 0.35, 0.08, 1)
            )

        else:

            self.timer_text.setFg(
                (0.02, 0.85, 1, 1)
            )

    # ==============================================
    # PAUSE GAME
    # ==============================================

    def pause_session(self):

        if self.session.state != (
            GameState.PLAYING
        ):

            return

        self.session.pause()

        super().toggle_simulation()

        self.set_gameplay_hud(False)

        self.countdown_text.hide()

        self.arcade_menu.show_pause()

        print("[ARCADE] Session paused.")

    # ==============================================
    # RESUME GAME
    # ==============================================

    def resume_session(self):

        if self.session.state != (
            GameState.PAUSED
        ):

            return

        self.arcade_menu.hide()

        self.session.resume()

        super().toggle_simulation()

        self.set_gameplay_hud(True)

        self.status_text.setText(
            "TARGET PRACTICE"
            if self.session.practice
            else "ARCADE SESSION ACTIVE"
        )

        print("[ARCADE] Session resumed.")

    # ==============================================
    # RESTART CURRENT SESSION
    # ==============================================

    def restart_session(self):

        self.begin_session(
            self.session_difficulty,
            self.session_practice,
            self.session_control
        )

    # ==============================================
    # FINISH GAME AND SHOW RESULTS
    # ==============================================

    def finish_session(self):

        if self.session.state != (
            GameState.PLAYING
        ):

            return

        super().stop_practice()

        score = self.scoring.score

        accuracy = self.scoring.get_accuracy()

        hits = self.scoring.hits

        results = {

            "score": score,

            "accuracy": accuracy,

            "hits": hits,

            "attempts": self.scoring.attempts,

            "best_combo": self.scoring.best_combo,

            "difficulty": (
                self.session.difficulty.name
            ),

            "rank": self.session.get_rank(
                score,
                accuracy,
                hits
            )

        }

        # Disable webcam during the results screen.
        self.activate_control_mode("keyboard")

        self.session.finish()

        self.simulation_paused = True

        self.set_gameplay_hud(False)

        self.countdown_text.hide()

        self.scoring.save_high_score()

        self.arcade_menu.show_results(results)

        print(
            f"[ARCADE] Final rank: "
            f"{results['rank']}"
        )

        print(
            f"[ARCADE] Final score: {score}"
        )

        print(
            f"[ARCADE] Accuracy: {accuracy:.1f}%"
        )

    # ==============================================
    # RETURN TO MAIN MENU
    # ==============================================

    def return_to_menu(self):

        if self.practice_active:

            super().stop_practice()

        self.simulation_paused = False

        self.activate_control_mode("keyboard")

        self.session.return_to_menu()

        self.camera_wait = False

        self.go_timer = 0.0

        self.combat_animator.reset()

        self.robot_animator.reset()

        self.robot_animator.enabled = True

        self.arena.animation_enabled = True

        self.set_gameplay_hud(False)

        self.countdown_text.hide()

        self.set_menu_camera()

        # Keep normal idle animation running
        # behind the menu.
        self.simulation_paused = False

        self.arcade_menu.show_main()

        print("[ARCADE] Main menu.")

    # ==============================================
    # CONTEXT-SENSITIVE KEYBOARD CONTROLS
    # ==============================================

    def handle_escape(self):

        state = self.session.state

        if state == GameState.PLAYING:

            self.pause_session()

        elif state == GameState.PAUSED:

            self.resume_session()

        elif state in (
            GameState.RESULTS,
            GameState.COUNTDOWN
        ):

            self.return_to_menu()

        else:

            self.userExit()

    def handle_pause(self):

        if self.session.state == GameState.PLAYING:

            self.pause_session()

        elif self.session.state == GameState.PAUSED:

            self.resume_session()

    def handle_practice(self):

        if self.session.state == GameState.MENU:

            self.begin_session(
                self.arcade_menu.difficulty,
                True,
                self.arcade_menu.control_mode
            )

        elif (
            self.session.state == GameState.PLAYING
            and self.session.practice
        ):

            self.finish_session()

    def handle_restart(self):

        if self.session.state in (
            GameState.PLAYING,
            GameState.PAUSED,
            GameState.RESULTS
        ):

            self.restart_session()

    def handle_control_switch(self):

        # Allow mode switching in unlimited practice.
        # Arcade mode keeps the original control mode.
        if (
            self.session.state == GameState.PLAYING
            and self.session.practice
        ):

            super().toggle_motion_mode()

            self.session_control = (

                "webcam"

                if self.motion_mode

                else "keyboard"

            )

    def handle_hud(self):

        if self.session.state == GameState.PLAYING:

            super().toggle_interface()

    # ==============================================
    # BLOCK PUNCHES OUTSIDE ACTIVE GAMEPLAY
    # ==============================================

    def keyboard_action(self, action):

        if not hasattr(self, "session"):

            return

        if self.session.state != GameState.PLAYING:

            return

        super().keyboard_action(action)

    # ==============================================
    # MAIN ARCADE UPDATE LOOP
    # ==============================================

    def update(self, task):

        # Use a real clock for the arcade timer.
        now = time.perf_counter()

        previous = getattr(
            self,
            "last_update_time",
            now
        )

        dt = max(
            0.0,
            now - previous
        )

        self.last_update_time = now

        if not hasattr(self, "session"):

            return super().update(task)

        state = self.session.state

        if state == GameState.COUNTDOWN:

            self.update_countdown(dt)

        elif state == GameState.PLAYING:

            finished = self.session.update(dt)

            self.update_timer()

            if finished:

                self.finish_session()

        # Update original graphics, motion,
        # collision detection and scoring.
        result = super().update(task)

        if self.session.state == GameState.PLAYING:

            self.update_target_difficulty()

            if self.go_timer > 0:

                self.go_timer = max(
                    0.0,
                    self.go_timer - dt
                )

                if self.go_timer <= 0:

                    self.countdown_text.hide()

        return result

    # ==============================================
    # APPLICATION CLEANUP
    # ==============================================

    def userExit(self):

        if hasattr(self, "arcade_menu"):

            self.arcade_menu.destroy()

        if hasattr(self, "countdown_text"):

            self.countdown_text.destroy()

        super().userExit()
