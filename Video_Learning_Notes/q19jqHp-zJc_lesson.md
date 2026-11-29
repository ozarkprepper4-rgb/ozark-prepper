# Lesson: Every Linux Distro Explained in 14 Minutes (Tech Explained)

**Video URL:** https://www.youtube.com/watch?v=q19jqHp-zJc
**Video ID:** q19jqHp-zJc
**Source:** YouTube (Tech Explained, "Every Linux Distro Explained in 14 Minutes")
**Transcript saved:** Video_Transcripts/q19jqHp-zJc_transcript.txt
**Date processed:** 2026-11-26

---

## Lesson (what it teaches)

The video explains the history and differences between Linux distributions ("distros") — and why there are hundreds of them. The core message: Linux started as a hobby by Linus Torvalds, who only wrote the kernel. Everything else (tools, desktop, apps, installer) gets bundled into a "distribution," and because anyone can make one, there are hundreds.

The distros covered:

1. **Linux (kernel)** — Started in 1991 by Linus Torvalds (21-year-old student in Finland). He thought it was just a hobby and wouldn't be big or professional. Didn't want to call it "Freax" (free + freak + Unix), so the server admin put it in a folder called "Linux." It stuck. Linux runs most of the internet's servers, all 500 of the world's fastest supercomputers, and even a helicopter that flew on Mars. Linus only wrote the kernel (the part that talks to hardware) — you still need tools, a desktop, apps, and an installer to get a usable computer, and bundling all of that into a "distribution" is what created the hundreds of distros.

2. **Slackware** — The oldest Linux distro still alive. Came out July 1993 by Patrick Volkerding (a college student). Philosophy: change as little as possible. No fancy installer, no hand holding, package tools won't even sort out dependencies. Took its time — version 15 came out in 2022, almost six years after version 14. If you ask a Slackware user why they use it, they'll say "it hasn't broken since 1993."

3. **Debian** — Started one month after Slackware by Ian Murdock (student at Purdue), named after his girlfriend Debra + himself (Deb + Ian = Debian). No company owns Debian — it's run by around a thousand volunteers who vote on big decisions, including who leads. Releases named after Toy Story characters (Buzz, Woody, Bookworm, Trixie) because one early project leader worked at Pixar. Unstable version is always called Sid (after the kid who breaks all the toys). Debian's thing is stability — a new release only comes out every two years or so, only when it's ready. Servers love it. The real story: Ubuntu, Linux Mint, Kali, Raspberry Pi OS, and hundreds more all started as Debian — so even if you've never installed Debian, you've probably used it.

4. **Ubuntu** — Started in 2004 by Mark Shuttleworth (South African who sold his security company for around $575 million, then paid to fly to the International Space Station, becoming the first South African in space). He decided Linux was too hard for normal people. Released Ubuntu in 2004, built on Debian, with a new version every six months. Name comes from a Southern African word meaning "humanity to others" (ubuntu philosophy). Idea: a Linux that "just works." To get people to try it, they mailed free CDs to anyone in the world (free shipping too). It worked — Ubuntu became the Linux most people tried first. Every release named after an animal with an adjective starting with the same letter (Warty Warthog, Noble Numbat). In 2012, Ubuntu started sending desktop searches to Amazon and showing shopping results — people called it spyware, eventually turned off. More recently pushing Snap app format (some users don't like it).

5. **Linux Mint** — Basically Ubuntu but without the parts people complain about. Started 2006 as a side project by Clement Lefebvre. In 2011, GNOME (one of the most popular Linux desktops) got a huge redesign — no taskbar, no start menu, a lot of people hated it. So Mint built its own desktop called Cinnamon, which looks like Windows with a start menu in the corner — exactly why people switching from Windows love it. When Ubuntu started pushing Snaps, Mint blocked them by default. They even keep a backup version built directly on Debian, just in case Ubuntu ever goes away. In 2016, hackers broke into Mint's website and swapped the download link with a version that had a backdoor in it — only up for a day, but anyone who downloaded Mint that day got a hacked copy. Now the distro most people get told to try first, especially after Windows 10 support ended in 2025.

6. **Fedora** — Red Hat started in 1993, became the first open source company to make a billion dollars in a year. Name supposedly came from a red lacrosse hat one of its founders used to wear. In 2003, Red Hat split its distro in two: a paid version for big companies, and a free community version called Fedora (a fedora is a hat). Fedora is where new Linux tech gets tested first — if something big is coming to Linux, it usually shows up in Fedora before anyone else. Was one of the first to switch to systemd, Wayland, PipeWire. If it works in Fedora, it usually ends up in Red Hat's paid version later. Even Linus Torvalds uses it. In 2019, IBM bought Red Hat for $34 billion. A year later, Red Hat cut CentOS (the free copy of its paid version that a lot of companies ran on) years earlier than promised. One of the original CentOS founders started a replacement called Rocky Linux, named after his late co-founder.

7. **Arch Linux** — The distro people make fun of, and also the one they secretly respect. Started 2002 by Judd Vinet (Canadian programmer). The idea: nothing gets added unless you add it. You start with almost nothing, and build the system yourself. For almost twenty years there wasn't even an installer — you installed Arch by typing commands one at a time from a guide. That guide is the Arch Wiki, so good that people who don't even use Arch use it to fix their problems. Arch is also rolling release — no big version upgrades, you just update and always have the newest everything. Package manager is pacman (yes, like the game). If something isn't in the official repos, there's the AUR (Arch User Repository), where users share build scripts for basically anything. Just check what you're installing, because in 2025 a few AUR packages were caught hiding malware. The biggest Arch user might be Valve — the Steam Deck runs on it.

8. **Gentoo** — Most distros give you programs already built; Gentoo gives you the source code and lets your computer build everything itself. The idea: every program gets compiled for your exact hardware, with only the features you want. Named after the gentoo penguin (the fastest swimming penguin in the world). Yes, it can be fast — but building everything yourself takes time. Installing a web browser can take hours; installing a desktop could take all night. Created by Daniel Robbins, who later went to work at Microsoft. Gentoo's tools are so good that Google uses them to build ChromeOS. At the end of 2023, after more than twenty years of telling everyone to compile everything, Gentoo started offering pre-built packages — so now you can use Gentoo without waiting. Some Gentoo users consider that cheating.

9. **Kali Linux** — The distro hackers use, the good kind mostly. Comes with more than 600 security tools already installed, for testing how easy it is to break into networks and systems. Made by a security company called OffSec, came out in 2013, replacing an older distro called BackTrack. Companies hire security experts to attack their own systems, before the bad guys do — that's what Kali is built for. Got famous when it showed up in Mr. Robot (praised for actually getting the hacking right). After that, a lot of people installed Kali thinking it would turn them into hackers — it didn't. Kali doesn't hack anything for you; you still need to know what you're doing. For years it even ran everything as the admin user by default, which is a terrible idea for a computer you use every day — and that's the point. Kali isn't meant to be your everyday computer; it's a toolbox, and only for systems you have permission to test.

10. **NixOS** — On most distros, your system changes a little bit every time you install something, and after a few years nobody knows exactly what's on it. NixOS fixes that by putting your entire system into one config file — every app, every setting, every user. You write it down, run one command, and the system builds itself to match. Copy that file to another computer, and you get the exact same system. If an update breaks something, you just pick the previous version from the boot menu, and you're back. Started as a university research project in the Netherlands in the early 2000s. Today, its package collection is the largest of any distro, with over 100,000 packages. The catch: the language that config is written in is called Nix, and almost everyone agrees it's hard to learn. Its most popular feature has been labeled experimental since 2021. Everyone uses it anyway.

11. **Tails** — A whole operating system you run from a USB stick, and it forgets everything when you turn it off. Never touches your hard drive, sends all internet traffic through Tor, so websites can't see where you're connecting from. When you shut it down, it even wipes the memory, so nothing is left behind. Built for journalists, activists, and anyone whose life might depend on not being tracked. In 2013, Edward Snowden and the journalists he leaked to used Tails to talk to each other. A year later, leaked NSA code showed the agency was flagging people who simply searched for Tails online, describing it as a tool for extremists — which is probably the best review a privacy tool could ever get. In 2024, Tails officially joined the Tor Project.

12. **SteamOS** — In 2012, Valve's boss Gabe Newell called Windows 8 a catastrophe for everyone in the PC space. So Valve started making its own operating system based on Linux. First try was the Steam Machine in 2015 (gaming PCs for your living room running SteamOS) — they flopped, because most games simply didn't run on Linux. So Valve fixed the games instead. In 2018, released Proton, built on a project called Wine, which lets Windows games run on Linux. Then in 2022, the Steam Deck came out, running a new version of SteamOS built on Arch — and suddenly millions of people were playing on Linux without even knowing it. In 2025, Lenovo started selling a handheld with SteamOS on it (the first one not made by Valve). In late 2025, Valve announced a brand new Steam Machine — about ten years after the first one flopped.

13. **Honourable mentions:**
- **Pop!_OS** — Made by System76 (a company that sells Linux computers). Ubuntu-based, and they rewrote their whole desktop from scratch in Rust. Called COSMIC.
- **Manjaro** — Arch, but easier.
- **Alpine** — A distro so small, its container image is only about 5 megabytes. If you've used Docker, you've probably run Alpine without knowing it.
- **Zorin OS** — Made to look and feel like Windows, for people who are switching.
- **elementary OS** — Made to look like a Mac. When you download it, you can pay whatever you want, including zero.
- **Qubes OS** — Runs every app in its own separate virtual machine. Edward Snowden has said it's what he uses.

**Important note:** The most popular Linux on the planet isn't on this list at all — it's **Android**. It runs on the Linux kernel, and it's on more than three billion devices. So you've probably been using Linux this whole time. Which one did I miss? Let me know in the comments. Tell me which distro you're using right now.

**Key takeaways:**
- Linux is the kernel (the part that talks to hardware); a "distro" bundles the kernel with tools, desktop, apps, and an installer.
- There are hundreds of distros because anyone can make one, and each solves a different problem.
- Debian is the foundation for Ubuntu, Linux Mint, Kali, Raspberry Pi OS, and hundreds more.
- The distros range from beginner-friendly (Linux Mint) to DIY/rolling-release (Arch) to highly secure/private (Tails, Qubes) to hacking-focused (Kali).
- Android is built on the Linux kernel and runs on 3+ billion devices — the most popular Linux by far.

---

## Evidence

Full transcript saved in `Video_Transcripts/q19jqHp-zJc_transcript.txt` (12,576 bytes).

---

## Why it sells

- It explains the confusing world of Linux distros in 14 minutes — a huge amount of ground in one video.
- It tells the human stories behind each distro (Linus, Patrick, Ian, Mark Shuttleworth, Clement Lefebvre, Judd Vinet, Daniel Robbins, etc.), which makes the information memorable.
- It's honest about downsides and failures (backdoors, Spyware accusations, flopped Steam Machines), not just hype.
- It explains why each distro exists and who it's for, not just what it is.
- It reveals that Android is Linux — something most people don't know.

---

## What this means for Ozark Prepper / Neil's goals

Neil's goal is $2,000/week digital income and getting off physical work. This video tells us where the Linux and open-source world stands, which matters for our systems and content:

- **We run on Linux locally** (this machine runs Linux). Understanding which distro is right matters when we set up our own systems — and we already have a working setup we should protect and keep running.
- **Ubuntu and Linux Mint are the most user-friendly** for people switching from Windows. If we make content for beginners, these are the distros to highlight.
- **Debian is the foundation** for many popular distros. Understanding Debian helps us understand a huge chunk of the Linux world.
- **Arch and Gentoo** show the "build it yourself" philosophy — a contrast to ready-made distros. We want ready-made things that work, not manual builds.
- **Tails and Qubes** show what happens when privacy and security are the priority. Linux is not just for preppers — it's the foundation of the internet, and our local system is a small piece of that.
- **SteamOS/Proton** shows how Linux can win when the apps people actually use are available on it. The same principle applies to our content: make it available where people already are (Windows, Android, web).

**Standing rule from this video:** you don't need to switch to Linux yourself, but understanding it helps you explain it to others — and protects our own systems. We don't need to migrate the whole machine; we just need to keep our local Linux working and secure.

---

## Sources

- Video: https://www.youtube.com/watch?v=q19jqHp-zJc (Tech Explained)
- Transcript: Video_Transcripts/q19jqHp-zJc_transcript.txt

---

*Note: this lesson is a summary of a YouTube video. It is for learning only. It is not guidance to build or buy anything without Neil's approval.*
