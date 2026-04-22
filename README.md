# Chrome Profile Manager

Desktop GUI to create and launch isolated Google Chrome profiles on Windows.

## Features

- Create a new Chrome profile folder with a custom name
- List existing profiles
- Launch Chrome with an isolated `--user-data-dir`
- Simple desktop interface built with `tkinter`
- No external Python dependencies

## Requirements

- Windows
- Python 3.10+
- Google Chrome installed

## Run

```powershell
python chrome_profile_manager_gui.py
```

To avoid opening a terminal window, you can also rename the file to `.pyw` and run it with Windows.

## Project Structure

```text
.
├── chrome_profile_manager_gui.py
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Safety Notes

This repository is safe to publish **as long as you do not commit profile data**.

Never commit the generated `chrome_profiles/` folder, because it may contain:
- browsing history
- cookies
- local storage
- saved sessions
- authentication tokens

The included `.gitignore` already excludes that folder.

## Recommended Git Workflow

```powershell
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

## License

MIT
