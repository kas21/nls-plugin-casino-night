# Casino Night Board Plugin

A fun plugin for the NHL LED Scoreboard that displays random text messages, images, and animated GIFs.

## Features

- Display random text messages from a configurable list
- Display all images (PNG, JPG) and animated GIFs sequentially
- Multiple display modes: text-only, image-only, or random selection
- In image mode, cycles through ALL images/GIFs before moving to next board
- Sequential playback in alphabetical order by filename
- Configurable display duration for static images and GIF loop count
- Support for both 64x32 and 128x64 displays

## Installation

### 1. Clone or Copy Plugin

If developing, symlink this directory to the scoreboard plugins:

```bash
cd /path/to/nhl-led-scoreboard/src/boards/plugins
ln -s /path/to/nls-plugins/casino_night casino_night
```

### 2. Create Configuration

```bash
cd /path/to/nls-plugins/casino_night
cp config.sample.json config.json
nano config.json
```

### 3. Configure the Plugin

Edit `config.json` with your preferences:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `enabled` | Boolean | true | Enable/disable the board |
| `display_seconds` | Integer | 5 | Seconds to display each item (ignored for GIFs which play their full animation) |
| `text_color` | String | "white" | Color for text messages |
| `mode` | String | "text" | Display mode: "text", "image", or "random" |
| `gif_loops` | Integer | 1 | Number of times to loop GIF animations (1 = play once) |
| `random_texts` | Array | See sample | List of messages to randomly display |
| `image_directory` | String | "assets" | Directory containing images to display |

### 4. Add Images and GIFs (Optional)

Place image files (PNG, JPG) and animated GIFs in the `assets` directory:

- Static images (PNG, JPG) will be automatically resized to fit your display
- Animated GIFs will play at their native frame rate and be resized to fit
- GIFs will loop the number of times specified in `gif_loops` configuration
- Images are played sequentially in alphabetical order by filename
- **Important**: When this board is displayed, it will show ALL images/GIFs in the directory before returning to the board rotation
- Each static image displays for `display_seconds`, each GIF plays for its full duration × `gif_loops`

### 5. Add to Board Rotation

Edit `/path/to/nhl-led-scoreboard/config/config.json`:

```json
"states": {
    "off_day": [
        "casino_night",
        "clock",
        "scoreticker"
    ]
}
```

### 6. Restart Scoreboard

```bash
sudo systemctl restart nhl-scoreboard
```

## Configuration Examples

### Text Only Mode

```json
{
  "enabled": true,
  "display_seconds": 3,
  "text_color": "gold",
  "mode": "text",
  "random_texts": [
    "Let's Play!",
    "Good Luck!",
    "Roll the Dice!"
  ]
}
```

### Image Only Mode

```json
{
  "enabled": true,
  "display_seconds": 8,
  "mode": "image",
  "gif_loops": 1,
  "image_directory": "assets"
}
```

**How it works**: If you have 5 images/GIFs in the assets folder, the board will display all 5 sequentially (in alphabetical order) before moving to the next board in rotation. With `display_seconds: 8`, each static image shows for 8 seconds. GIFs play their full animation based on `gif_loops`.

### Random Mode (Mix of Text and Images)

```json
{
  "enabled": true,
  "display_seconds": 5,
  "text_color": "white",
  "mode": "random",
  "random_texts": [
    "Casino Night!",
    "Jackpot!"
  ],
  "image_directory": "assets"
}
```

## Directory Structure

```
casino_night/
├── plugin.json           # Plugin metadata
├── __init__.py           # Module initialization
├── board.py              # Board implementation
├── config.sample.json    # Sample configuration
├── config.json           # Your configuration (create from sample)
├── layout_64x32.json     # Layout for 64x32 displays
├── layout_128x64.json    # Layout for 128x64 displays
├── README.md             # This file
├── assets/               # Place your images here
├── data/                 # Plugin data directory
└── docs/                 # Additional documentation
```

## Customization

### Adding More Text Messages

Edit your `config.json` and add more messages to the `random_texts` array:

```json
"random_texts": [
  "Casino Night!",
  "Good Luck!",
  "Winner Winner!",
  "Your custom message here"
]
```

### Using Custom Images

1. Add your images (PNG, JPG, or GIF) to the `assets` directory
2. Images will be automatically resized to match your display dimensions
3. Set `mode` to `"image"` or `"random"` in your config

### Adjusting Layout

Edit `layout_64x32.json` or `layout_128x64.json` to adjust text positioning:

```json
{
  "casino_night": {
    "message": {
      "position": ["50%", 28],
      "align": "center-center",
      "font": "large"
    }
  }
}
```

## Troubleshooting

### No images appearing?

- Check that images exist in the `assets` directory
- Verify `mode` is set to `"image"` or `"random"`
- Check logs for errors: `sudo journalctl -u nhl-scoreboard -f`

### Text not centered?

- Review the layout JSON file for your display size
- Adjust the `position` values to fine-tune placement

### Plugin not loading?

- Verify the symlink is correct: `ls -la /path/to/nhl-led-scoreboard/src/boards/plugins/`
- Check that `enabled` is `true` in both `plugin.json` and `config.json`
- Ensure the plugin is added to your states in the main config

## Version History

- **1.0.0** - Initial release
  - Random text display
  - Random image display
  - Multiple display modes
  - Configurable colors and timing

## Author

kas

## License

Same as NHL LED Scoreboard parent project
