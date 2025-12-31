"""
Casino Night Board implementation.

Displays random text and images on the LED matrix.
"""
import logging
import random
from pathlib import Path
from time import sleep

from PIL import Image
from boards.base_board import BoardBase

from . import __board_name__, __description__, __version__

debug = logging.getLogger("scoreboard")


class CasinoNightBoard(BoardBase):
    """
    Casino Night Board - Displays random text and images.

    This board can be configured to show random messages and/or images
    from a configured set, making it suitable for entertainment displays.
    """

    def __init__(self, data, matrix, sleepEvent):
        super().__init__(data, matrix, sleepEvent)

        # Board metadata from package
        self.board_name = __board_name__
        self.board_version = __version__
        self.board_description = __description__

        # Get plugin-specific configuration with defaults
        self.display_seconds = self.board_config.get("display_seconds", 5)
        self.text_color = self.board_config.get("text_color", "white")
        self.enabled = self.board_config.get("enabled", True)

        # Random text options
        self.random_texts = self.board_config.get("random_texts", [
            "Casino Night!",
            "Good Luck!",
            "Place Your Bets!",
            "Feeling Lucky?"
        ])

        # Image directory (relative to plugin directory)
        self.image_directory = self.board_config.get("image_directory", "assets")

        # Mode: 'text', 'image', or 'random' (randomly choose between text and image)
        self.mode = self.board_config.get("mode", "text")

        # Number of times to loop GIF animations
        self.gif_loops = self.board_config.get("gif_loops", 1)

        debug.info(f"Casino Night Board initialized (v{self.board_version})")
        debug.debug(f"Display seconds: {self.display_seconds}, Mode: {self.mode}")

    def render(self):
        """
        Render the Casino Night board.

        Loops through all images/GIFs or displays text based on configuration.
        """
        if not self.enabled:
            debug.debug("Casino Night Board is disabled")
            return

        # Determine what to display
        display_mode = self.mode
        if display_mode == "random":
            display_mode = random.choice(["text", "image"])

        if display_mode == "image":
            self._render_all_images()
        else:
            self._render_random_text()
            self.matrix.render()
            self.sleepEvent.wait(self.display_seconds)

    def _render_random_text(self):
        """Render a random text message from the configured list."""
        if not self.random_texts:
            debug.warning("No random texts configured")
            return

        text = random.choice(self.random_texts)

        # Try to use layout if available
        layout = self.get_board_layout('casino_night')

        if layout and "message" in layout:
            self.matrix.draw_text_layout(
                layout["message"],
                text,
                fillColor=self.text_color
            )
        else:
            # Fallback to centered text
            font = self.data.config.layout.font
            center_y = self.display_height // 2
            self.matrix.draw_text_centered(
                center_y,
                text,
                font,
                self.text_color
            )

    def _render_all_images(self):
        """Loop through and display all images sequentially."""
        # Get plugin directory
        plugin_dir = Path(__file__).parent
        image_dir = plugin_dir / self.image_directory

        if not image_dir.exists():
            debug.warning(f"Image directory not found: {image_dir}")
            # Fallback to text
            self.matrix.clear()
            self._render_random_text()
            self.matrix.render()
            self.sleepEvent.wait(self.display_seconds)
            return

        # Get all image files sorted alphabetically
        image_files = sorted(
            list(image_dir.glob("*.png")) +
            list(image_dir.glob("*.jpg")) +
            list(image_dir.glob("*.gif"))
        )

        if not image_files:
            debug.warning(f"No images found in {image_dir}")
            # Fallback to text
            self.matrix.clear()
            self._render_random_text()
            self.matrix.render()
            self.sleepEvent.wait(self.display_seconds)
            return

        # Loop through all images
        for index, image_path in enumerate(image_files):
            debug.debug(f"Displaying image {index + 1}/{len(image_files)}: {image_path.name}")

            try:
                self.matrix.clear()

                # Check if it's a GIF (animated)
                if image_path.suffix.lower() == '.gif':
                    #Play casino.gif 10 times
                    if image_path.name.lower() == 'casino.gif':
                        self.gif_loops = 3
                    else:
                        self.gif_loops = 2

                    while self.gif_loops > 0:
                        self._play_gif(image_path)
                        self.gif_loops -= 1
                        debug.debug(f"Completed loop for {image_path.name}, remaining loops: {self.gif_loops}")
                else:
                    # Load and display static image
                    img = Image.open(image_path)

                    # Resize to fit display if needed
                    if img.size != (self.display_width, self.display_height):
                        img = img.resize(
                            (self.display_width, self.display_height),
                            Image.Resampling.LANCZOS
                        )

                    # Convert to RGB if necessary
                    if img.mode != "RGB":
                        img = img.convert("RGB")

                    # Draw and render the image
                    self.matrix.draw_image((0, 0), img)
                    self.matrix.render()

                    # Wait for configured display time (for static images)
                    self.sleepEvent.wait(self.display_seconds)

            except Exception as e:
                debug.error(f"Error loading image {image_path}: {e}")
                # Continue to next image on error
                continue

    def _play_gif(self, gif_path):
        """
        Play an animated GIF file.

        Args:
            gif_path: Path to the GIF file
        """
        try:
            im = Image.open(gif_path)

            # Set the frame index to 0
            frame_num = 0
            # Number of times to loop the animation (configurable)
            num_loops = self.gif_loops
            self.matrix.clear()

            # Go through the frames
            loop_count = 0
            while loop_count < num_loops:
                try:
                    im.seek(frame_num)
                except EOFError:
                    # Reached end of GIF
                    loop_count += 1
                    if loop_count == num_loops:
                        return
                    frame_num = 0
                    im.seek(frame_num)

                # Resize frame if needed
                frame = im.copy()
                if frame.size != (self.display_width, self.display_height):
                    frame = frame.resize(
                        (self.display_width, self.display_height),
                        Image.Resampling.LANCZOS
                    )

                # Convert to RGB if necessary
                if frame.mode != "RGB":
                    frame = frame.convert("RGB")

                # Draw and render the frame
                self.matrix.draw_image((0, 0), frame)
                self.matrix.render()

                frame_num += 1
                # Sleep for frame duration (default ~100ms for smooth animation)
                self.sleepEvent.wait(0.1)

        except Exception as e:
            debug.error(f"Error playing GIF {gif_path}: {e}")
            # Fallback to text on error
            self._render_random_text()
