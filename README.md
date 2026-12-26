# KonaWidget

A pixel-art korat cat who lives on your Windows taskbar.

![Him in his everyday spots](pictures/everyday.png)

He naps, stretches, watches your mouse and now and then climbs into a box. The seasons, holidays, time of day and moon outside follow the real ones, and so does the weather if you tell him your city.

| | | |
|---|---|---|
| ![Day turns to night](pictures/day-to-night.gif) | ![Rain comes and goes](pictures/rain.gif) | ![He hops into a box](pictures/box.gif) |

## Get him

1. Download **[KonaWidget.exe](https://github.com/ksaulnivr/KonaWidget/releases/latest/download/KonaWidget.exe)**.
2. Open it. Windows may say "Windows protected your PC", because he isn't from a registered company. Choose **More info**, then **Run anyway**.
3. Tell him your birthday, so he can throw you a party on the day. In the same box he offers to move into a folder of his own and to start with Windows.

After that he is in your Start menu.

He is made for Windows 11 and needs nothing else installed.

To stay safe, only get him from this page, and let him have the folder of his own: other websites can leave files in Downloads, but not in there. He never needs administrator rights.

## Living with him

- **Click him**, or anything around him, to see what happens.
- **Drag him** along the taskbar to move him. He holds on, ears back, and shakes himself off when you let go.
- **Hide him** when you need the space: point at him and click the little arrow. He ducks down behind the taskbar with only his ears showing. Click them to bring him back.
- **Right-click him** to choose his place, pose, size or weather, or to have him start with Windows.

## Updates

He looks here for a new version once a day and switches to it by himself. Every version is signed, and he won't take one that isn't. When something has changed, he tells you in a speech bubble. To turn updates off, or to read the news again, right-click him and look under **Updates**.

## Removing him

Open Windows **Settings**, choose **Apps**, then **Installed apps**. Find KonaWidget, click the three dots and choose **Uninstall**. That takes away everything of his: the app, his settings, and his places in the Start menu and at startup.

If he isn't in that list, he is still in your Downloads folder or on your desktop. Right-click him, choose **Quit**, and delete `KonaWidget.exe` and his `settings.txt`.

## Privacy

Your birthday and city stay in `settings.txt` on your computer. If you tell him your city, he looks it up on [Open-Meteo](https://open-meteo.com) and gets its weather from there. He also asks GitHub for new versions. That is all he goes online for.

## Making him yourself

He is drawn by Python (with NumPy and Pillow) and built with the C# compiler that comes with Windows.

```powershell
python pixel.py pack
.\build.ps1 -PackDir (Resolve-Path pack) -OutFile "$PWD\KonaWidget.exe"
```

![Seasons and holidays](pictures/seasons-and-holidays.png)
