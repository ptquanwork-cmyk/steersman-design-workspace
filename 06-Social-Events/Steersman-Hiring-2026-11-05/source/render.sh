#!/bin/sh
# Renders both sizes with headless Chrome. Run from this folder.
C="/c/Program Files/Google/Chrome/Application/chrome.exe"; U="file:///$(pwd -W)/poster.html"
"$C" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1080,1350 --screenshot="$(pwd -W)/../Steersman-Hiring-Post-1080x1350.png" "$U"
"$C" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1080,1920 --screenshot="$(pwd -W)/../Steersman-Hiring-Story-1080x1920.png" "$U?story"
