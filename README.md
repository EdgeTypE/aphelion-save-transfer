# Aphelion Xbox to Steam Save Transfer Tool

This Python script automates the transfer of save games from the Xbox Game Pass / Microsoft Store version of Aphelion to the Steam version.

## Prerequisites

1. Python 3.x must be installed on your system.
2. You must have a save file already existing on the Steam version. If you do not have one, start a new game on Steam and play until the first save point to generate the necessary file structure.
3. Backup your save directories before running any scripts to prevent data loss.

## How it Works

The script scans the Xbox Windows Game Save (WGS) directory, identifies the most recent save data based on file size and modification time, and copies it to the Steam save directory. It automatically renames the files to match the Steam naming convention and creates a backup of your existing Steam saves before overwriting them.

## Usage

1. Close the game on both platforms.
2. Open a terminal or PowerShell.
3. Navigate to the directory containing the script.
4. Run the script:
   ```bash
   python PIO_AutoSync.py
   ```
5. Launch the game on Steam. If prompted with a Cloud Sync conflict, choose to upload the local files to the cloud.

## Supported Files

The tool attempts to sync the following:
- Main Save Progress (PIOAS...)
- User Settings
- Machine Settings
- Collectibles Data

## Disclaimer

This tool is not official and is provided as is. Use at your own risk. Always maintain backups of your game data.
