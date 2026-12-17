# dwm-qud

A customised fork of [dwm](https://dwm.suckless.org/) for Fedora 44, featuring a [Caves of Qud](https://cavesofqud.com/) inspired aesthetic, configurable window styling and a lightweight X11 desktop environment.

## Installation

The installation script is intended for **Fedora Linux 44**.

```bash
git clone https://github.com/lyrashmi/dwm-qud.git
cd dwm-qud
./install.sh
```

## Screenshots

![dwm-qud example 1](example1.jpg)

![dwm-qud example 2](example2.jpg)

## Configuration

Appearance settings can be customised in:

`config/themes.toml`

### SABnzbd (optional)

The primary Quickshell panel shows the first active download immediately to the left of the running applications. The indicator uses no space when paused, queued, processing, idle or unreachable.

`󰇚32M Ubuntu… 67%`

Hover for the full filename, speed, downloaded and total sizes, ETA and remaining queue count. Left-click to open SABnzbd in your default browser.

The widget uses Python 3 (standard library only). Skip setup if you don't use SABnzbd.

1. In SABnzbd, copy the **API Key** from **Settings > General**.
2. From the repository root, create the private file if it doesn't already exist.

   ```bash
   mkdir -p ~/.config/dwm-qud
   file="$HOME/.config/dwm-qud/sabnzbd.json"
   test -e "$file" || install -m 600 examples/sabnzbd.example.json "$file"
   chmod 600 "$file"
   ```

3. Edit `~/.config/dwm-qud/sabnzbd.json` and paste the key between the empty quotes. Replace the example port `8081` with your SABnzbd port. Use the web interface URL, including any base path. Use HTTPS for remote servers.

   ```json
   {
     "url": "http://localhost:8081/",
     "apiKey": ""
   }
   ```

**Never commit real API keys.** Keep the repository example blank.

The widget rereads the file automatically. Allow up to 10 seconds after saving. If the indicator stays hidden during a download, check the URL in your browser, the API key, JSON syntax, file permissions (`600`) and available panel space. Log out and back in if Quickshell needs to reload after installation.

## Building

Build dependencies include a C compiler, `make`, X11 development libraries and the required pkg-config packages.

```bash
make
sudo make install
```

## Release

**Current version:** v0.2.0

[View releases](https://github.com/lyrashmi/dwm-qud/releases)
