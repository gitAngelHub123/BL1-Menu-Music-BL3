# BL1 Menu Music — Borderlands 3

**[English](#english) · [Español](#español)**

---

## English

A mod for **Borderlands 3** made with the [oak Python SDK](https://github.com/bl-sdk/oak-mod-manager).

### What it does
- Plays the **Borderlands 1 main menu music** in the Borderlands 3 main menu, in a loop.
- The BL3 menu music is silenced while it plays: **never both at once**.
- Disable the mod (or its option) and the BL3 music comes back right away.
- When you load into the game, the BL1 music stops and the game plays its normal music.

### Requirements
- [oak SDK for Borderlands 3](https://bl-sdk.github.io/oak-mod-db/) (v1.11 or newer).
- **Borderlands Game of the Year Enhanced** installed in any of your Steam libraries. The music is read from your own copy of the game (`Music_WAV.upk`); **no audio is included in this mod**. The first time it takes a few seconds to prepare the music; after that it is cached.

### Installation
1. Install the oak SDK.
2. Copy `MenuMusicBL1.sdkmod` into the game's `sdk_mods` folder.
3. Start the game. The mod is **enabled by default**; you can turn it off in **Mods** on the main menu.

**Linux / Steam Deck:** launch option `WINEDLLOVERRIDES="dsound=n,b" %command%`. GE-Proton9-22 recommended.

### Notes
- If Borderlands GOTY Enhanced is not found, the mod does nothing and the normal BL3 music plays.
- Uninstall: delete `MenuMusicBL1.sdkmod` (and, if you want, the `sdk_mods/settings/MenuMusicBL1` cache folder).

---

## Español

Mod para **Borderlands 3** hecho con el [SDK de Python oak](https://github.com/bl-sdk/oak-mod-manager).

### Qué hace
- Pone la **música del menú principal de Borderlands 1** en el menú principal de Borderlands 3, en bucle.
- Mientras suena, la música del menú de BL3 se silencia: **nunca suenan las dos a la vez**.
- Si desactivas el mod (o su opción), vuelve al tiro la música de BL3.
- Al entrar a la partida se apaga la de BL1 y el juego sigue con su música normal.

### Requisitos
- [SDK oak para Borderlands 3](https://bl-sdk.github.io/oak-mod-db/) (v1.11 o superior).
- **Borderlands Game of the Year Enhanced** instalado en cualquiera de tus bibliotecas de Steam. La música se lee de tu propia copia del juego (`Music_WAV.upk`); **el mod no incluye audio**. La primera vez tarda unos segundos en preparar la música; después queda guardada.

### Instalación
1. Instala el SDK oak.
2. Copia `MenuMusicBL1.sdkmod` en la carpeta `sdk_mods` del juego.
3. Abre el juego. El mod viene **activado por defecto**; puedes apagarlo en **Mods** del menú principal.

**Linux / Steam Deck:** opción de lanzamiento `WINEDLLOVERRIDES="dsound=n,b" %command%`. Se recomienda GE-Proton9-22.

### Notas
- Si no encuentra Borderlands GOTY Enhanced, el mod no hace nada y suena la música normal de BL3.
- Desinstalar: borra `MenuMusicBL1.sdkmod` (y, si quieres, la carpeta `sdk_mods/settings/MenuMusicBL1`).

---

Borderlands and its music belong to Gearbox Software / 2K. MIT License © 2026 Angel
