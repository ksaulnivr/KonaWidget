# Privacy

KonaWidget ("Kona Widget" in the Microsoft Store) is a cat for your Windows taskbar. He has no accounts, no ads and no tracking, and whoever makes him receives nothing from your computer.

## What he keeps, and where

- **Your birthday**, so he can throw you a party. It never leaves your computer.
- **Your city**, only if you give him one: its name and its rough position, to about 10 km.
- **How you like him**: his size, his place on the taskbar and so on.

This stays on your computer. In the Microsoft Store version it is encrypted for your Windows account and kept in the app's own folder, which Windows deletes when you uninstall him. In the version from GitHub it is a plain settings file next to him.

## What he sends, and to whom

Unless you give him a city, all he does is check for a new version of himself and, one day a year, ask what time it is (see below). If you give him one, he uses [Open-Meteo](https://open-meteo.com/en/terms), a weather service:

- the name you type, to look the city up;
- then the city's rough position, about every 15 minutes, to get its weather and what is coming in the next two hours.

If the city is in or near the United States, which includes southern Canada, northern Mexico and the Caribbean, he also looks at the live radar of the [National Weather Service](https://www.weather.gov/privacy), every two to five minutes, to see whether it is raining or snowing there now. He asks for a small piece of the radar map around the same rough position.

Your birthday is never sent. Like any website, both also see your internet address. Open-Meteo says it deletes its logs after 90 days. Both are asked over an encrypted connection (https).

To find out whether there is a new version of him, the Microsoft Store version asks the Microsoft Store through Windows, when he starts and about every six hours. The version from GitHub asks GitHub once a day, and installs what it finds unless you untick **Update automatically** in its menu. Neither sends your birthday or your city, though Microsoft or GitHub sees your internet address.

On New Year's Eve he also asks Microsoft's time server, time.windows.com, for the exact time, so his countdown is right. It is the server Windows itself uses to set its clock. The request holds nothing about you, though the server sees your internet address. It is not encrypted, because time servers don't offer that.

## Your choices

- **Turn the weather off:** right-click him, open **Weather** and untick **Match my weather**. He stops asking for it.
- **See or change** your birthday and city from the same right-click menu.
- **Delete everything:** uninstall him in Windows Settings, under Apps. If you have the version from GitHub and he isn't listed there, quit him and delete KonaWidget.exe and the settings file next to it.

## Questions

Ask on the [project's page](https://github.com/ksaulnivr/KonaWidget/issues). Questions there are public, so leave out anything private.

Last changed: January 1, 2027
