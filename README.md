# KonaWidget

A pixel-art korat cat who lives on your Windows taskbar.

![Him in his everyday spots](pictures/everyday.png)

He naps, stretches, watches your mouse and now and then climbs into a box. The seasons, holidays, time of day and moon outside follow the real ones, and so does the weather if you tell him your city.

| | | |
|---|---|---|
| ![Day turns to night](pictures/day-to-night.gif) | ![Rain comes and goes](pictures/rain.gif) | ![He hops into a box](pictures/box.gif) |

## Get him

1. Download **[KonaWidget.exe](https://github.com/ksaulnivr/KonaWidget/releases/latest/download/KonaWidget.exe)**.
2. Make a folder for him, such as `KonaWidget` in your Documents, and move the file there. He keeps his settings next to himself.
3. Open it. Windows may say "Windows protected your PC", because he isn't from a registered company. Choose **More info**, then **Run anyway**.
4. He asks for your birthday, so he can celebrate it.

He is made for Windows 11 and needs nothing else installed.

## Living with him

- **Click him**, or anything around him, to see what happens.
- **Drag him** along the taskbar to move him.
- **Right-click him** to choose his place, pose, size or weather, or to have him start with Windows.

## Updates

He looks here for a new version once a day and switches to it by himself. Every version is signed, and he won't take one that isn't. To turn this off, right-click him and look under **Updates**.

## Privacy

Your birthday and city stay in `settings.txt` on your computer. If you tell him your city, he looks it up on [Open-Meteo](https://open-meteo.com) and gets its weather from there. He also asks GitHub for new versions. That is all he goes online for.

## Making him yourself

He is drawn by Python (with NumPy and Pillow) and built with the C# compiler that comes with Windows.

```powershell
python pixel.py pack
.\build.ps1 -PackDir (Resolve-Path pack) -OutFile "$PWD\KonaWidget.exe"
```

![Seasons and holidays](pictures/seasons-and-holidays.png)
