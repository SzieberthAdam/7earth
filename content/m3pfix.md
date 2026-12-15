+++
title = "FiiO M3 Pro: patching beyond the last update"
short = "m3pfix"
deck = "The official firmware stopped with bugs still open. m3pfix fixes them in the machine code, on the player itself."
section = "Sound"
date = 2026-12-15
rank = 2
tags = ["Sound", "Code"]
+++

The FiiO M3 Pro is a small music player, and still a good one.
Its firmware FW1.1.1 came out in May 2021, and in July 2022 FiiO wrote that unless a major bug appeared, it would be the last [1].

By then the owners had listed on FiiO's forum what did not work: pauses inside gapless albums, accented letters shown wrongly, an equalizer that made everything quiet, freezes, and memory cards reported as damaged that were not.

m3pfix is a Windows program that fixes these faults on the player itself.
It needs no new firmware and no screwdriver, and everything it changes in the player program can be switched back.
It has 15 fixes and 14 new features, each with a switch of its own.

![The Bug fixes page of m3pfix, with a player connected](/static/img/m3pfix.png)

## Ten taps

FiiO signs its updates, and the player refuses any package without that signature, so a home-made firmware was never an option.
There is another way in.

On the About screen of the player, tap the row of the memory card ten times, quickly.
A box says *ADB MODE*, and the player now answers a computer over USB with a root shell, a command line that may read and change everything [2].
The factory left the root password empty.

Behind the menus is a small Linux computer with 64 MB of memory.
Nearly all that the owner sees and hears is the work of one program of 8 MB, called simply `player`.

## Patching a program without its source

FiiO never published the source code of `player`, only the machine code is there.
But the names of its functions were left in the file, so it can be taken apart and read, one instruction at a time.

A patch is then a change of a few bytes: four for the simplest, some 3,400 for the largest.
When new code needs room, it goes into functions that are in the file but that nothing calls any more.
Much of the new code was first run in an emulator on the PC, one instruction at a time, before it reached a real player.

## Five faults, explained

### The equalizer that turned everything down

Choose a custom equalizer setting, leave every band flat, and the music drops to a quarter of its level.
The player lowered the sound by a fixed 12 dB, so that no boost could ever overload it.
FiiO had also written a function that works out how much is really needed, but nothing called it.
Now the sound is lowered by the largest boost, and a flat curve costs nothing.

### The gap in gapless

The player opened the next song five seconds early, but did not start it until the current one had ended.
Then it filled a buffer, for up to three seconds, while the sound still waiting to be played lasted less than one.
The rest was silence.
The last moment of every song was lost as well.
Now the next song starts as soon as it is opened and queues up behind the current one.

### Chinese letters in European titles

Old song tags store a letter as one byte, and which letter it means depends on the language of the computer that wrote it.
The player only tried Chinese, Japanese and Korean, so a title like *Éva* came out with the wrong signs or as Chinese characters.
m3pfix lets you choose which encodings are tried and in what order, with presets by region.

### The clock that went back to 2020

Now and then the player woke up on 1 January 2020.
At every shutdown a start script of the system started the player program once more, by mistake.
If the settings were already out of reach by then, the program took itself for brand new and set the factory date.
It was a race, so it happened only sometimes.
The fix is one instruction.

### The dead strip at the bottom

Some buttons at the bottom of the screen needed many taps.
The lowest 17 pixels belonged to the gesture that swipes up to the Home screen, and a tap there never reached the button under it.
Now a tap goes to the button, and a swipe still goes Home.

## What is new

Some of the features were asked for on the forum, others came from daily use:

- ReplayGain, which makes all songs play equally loud;
- cue sheets that open like folders, with track numbers;
- a letter bar that follows the finger, with a mark for the place in the list;
- the bitrate in Track Info;
- a screen that wakes at a touch;
- a Home screen in any order, and a font of your own.

## Safety first

Changing the main program of a device is a good way to ruin it, so m3pfix is careful.

1. It changes nothing until it has copied the whole memory of the player to the PC, which takes about a minute and a half.
2. It works only if the player program is, byte for byte, the FW1.1.1 it knows.
3. It writes only the bytes that differ, then checks the whole file.
   If the check fails, it puts the old bytes back.
4. It never writes the bootloader, the kernel or the recovery system, so FiiO's official update can still restore the player.

## What is proven and what is not

All of this was tried on one player, mine.
The song tags, ReplayGain with FLAC and MP3 files, the cue sheet folders, the letter bar and the bottom buttons work there.
The gapless change shows in the log of the player between the songs of two whole albums, but nobody has judged it by ear yet.

The equalizer, the lock-screen picture and a font of your own are still to be checked, and the clock has to prove itself over more restarts.
So are the fixes for freezes and for memory cards, because those faults come when they like.
Two things did not work out: wider limits for what counts as a tap brought no improvement that could be measured, and the sudden restarts some owners reported are not explained yet.

The list of every fault, with its state, is public [3].

## Getting it

The source code and the documentation are on GitHub: [m3pfix](https://github.com/SzieberthAdam/m3pfix).
There is no ready-made program to download yet; it is built from the source with one command.
Every change has a page that says which bytes are written, why, and how to undo them [4].

m3pfix is not made, endorsed or supported by FiiO.
It changes the system of your player, and you use it at your own risk.

## References

1. FiiO (2021–2022). M3 Pro – Firmware download.
   FiiO forum, with the replies of the owners; the statement on the last update is reply 7, 2022-07-04.
   [forum.fiio.com](https://forum.fiio.com/note/showNoteContent.do?id=202105171714332143107)
2. SZIEBERTH Ádám (2026). FiiO M3 Pro: firmware reverse-engineering findings.
   [m3pfix/research/FINDINGS.md](https://github.com/SzieberthAdam/m3pfix/blob/main/research/FINDINGS.md)
3. SZIEBERTH Ádám (2026). M3 Pro: user-reported bugs and requests.
   [m3pfix/research/BUGS.md](https://github.com/SzieberthAdam/m3pfix/blob/main/research/BUGS.md)
4. SZIEBERTH Ádám (2026). m3pfix technical documentation.
   [m3pfix/docs/README.md](https://github.com/SzieberthAdam/m3pfix/blob/main/docs/README.md)
