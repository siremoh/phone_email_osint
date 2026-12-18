# Phone & Email OSINT

A Python command-line tool for public phone-number, email, IP, and archived-webpage lookups. It runs on Windows, Ubuntu, Arch Linux, Debian, and Termux (Android), as well as other platforms with a supported Python version.

## Requirements

- Python 3.10 or newer
- Internet access for lookups
- Git, if you plan to clone the repository

The tool uses Python packages listed in `requirements.txt`. Keep them isolated in a virtual environment; this also avoids conflicts with system-managed Python packages on Debian, Ubuntu, Arch, and Termux.

## Install

First clone the repository, or download and extract its ZIP file, then open a terminal in the `phone_email_osint` folder:

```text
git clone https://github.com/siremoh/phone_email_osint.git
cd phone_email_osint
```

### Windows (PowerShell)

Install Python 3.10+ and Git, then run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe osint_bot.py
```

Calling the virtual environment's Python directly avoids PowerShell activation-policy issues.

### Ubuntu and Debian

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python osint_bot.py
```

### Arch Linux

```bash
sudo pacman -Syu --needed python python-pip git
python -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python osint_bot.py
```

### Termux (Android)

Install Termux from a trusted source, open it, then run:

```bash
pkg update
pkg install python git
python -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python osint_bot.py
```

Termux does not use `sudo`; the tool runs in its terminal.

## Have I Been Pwned API key (optional)

An API key is needed only for the email breach lookup. Set `HIBP_API_KEY` in the terminal before starting the tool.

PowerShell:

```powershell
$env:HIBP_API_KEY = "YOUR_API_KEY"
.\.venv\Scripts\python.exe osint_bot.py
```

Linux and Termux:

```bash
export HIBP_API_KEY="YOUR_API_KEY"
.venv/bin/python osint_bot.py
```

The key is only set for the current terminal session. Do not share or commit it.

## Notes

- Run the commands from the repository directory. Search reports are written to a `results` folder there.
- Phone-number parsing uses Kenya (`KE`) as the default region; enter numbers in international format when possible.
- IP geolocation is approximate network-level information, not a person's precise location.
- Use the tool only for lawful, authorized research and respect the privacy and terms of the services queried.
