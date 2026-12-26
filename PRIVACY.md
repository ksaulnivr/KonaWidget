# Privacy

KonaWidget ("Kona Widget" in the Microsoft Store) is a cat for your Windows taskbar. He has no accounts, no ads and no tracking, and whoever makes him receives nothing from your computer.

## What he keeps, and where

- **Your birthday**, so he can throw you a party. It never leaves your computer.
- **Your city**, only if you give him one: its name and its rough position, to about 10 km.
- **How you like him**: his size, his place on the taskbar and so on.

This stays on your computer. In the Microsoft Store version it is encrypted for your Windows account and kept in the app's own folder, which Windows deletes when you uninstall him.

## What he sends, and to whom

Nothing, unless you give him a city. If you do, he uses [Open-Meteo](https://open-meteo.com/en/terms), a weather service:

- the name you type, to look the city up;
- then the city's rough position, about every half hour, to get its weather.

Your birthday is never sent. Like any website, Open-Meteo also sees your internet address. It says it deletes its logs after 90 days. Everything is sent over an encrypted connection (https).

The version from GitHub also asks GitHub once a day whether there is a new version. The Microsoft Store version doesn't; the Store takes care of that.

## Your choices

- **Turn the weather off:** right-click him, open **Weather** and untick **Match my weather**. He stops asking for it.
- **See or change** your birthday and city from the same right-click menu.
- **Delete everything:** uninstall him in Windows Settings, under Apps.

## Questions

Ask on the [project's page](https://github.com/ksaulnivr/KonaWidget/issues). Questions there are public, so leave out anything private.

Last changed: December 26, 2026
