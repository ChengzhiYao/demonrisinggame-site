---
title: AI companions in games and privacy: online vs offline AI compared
description: AI companions in games raise a privacy question: where do your words go? A plain comparison of online and offline AI, and why Demon Rising runs offline.
date: 2026-12-22
lang: en
image: /shots/sign.webp
---
More and more games let you talk to characters in your own words, and that raises a fair question about AI companions in games and privacy: when you type something to a character, where does it actually go? The answer depends on whether the AI runs online, on a company's server, or offline, on your own PC.

I make Demon Rising, a roguelite where you interview, haggle with and pay a whole army of talking demons. I had to choose between those two setups early on, so here's a plain comparison of both, including what each one is good at.

## How online AI in games works

With an online setup, the game sends what you type (and usually some context about the scene) over the internet to a server. A large model there writes the reply and sends it back.

That has real strengths:

- **Bigger models.** A server can run a much larger AI than a home PC, so replies can be longer, more knowledgeable and more flexible.
- **Updates without patches.** The developer can improve the AI on their end, and every player gets the change at once.
- **Lighter on your machine.** Your PC only has to display the text, so even a modest laptop can play.

It also comes with trade-offs:

- **You need a connection.** No internet, or a server outage, usually means no AI.
- **Your words leave your PC.** What happens to them next depends on the developer's and their AI provider's policies. Some keep logs, some don't, and as a player you mostly have to take their word for it.
- **Someone pays for every message.** Running a server costs money per conversation, which is why online AI often comes with an account, a subscription, usage limits, or all three.
- **It can go away.** If the service is shut down or gets too expensive to run, the AI part of the game can stop working, even though you bought it.

## How offline AI works

With an offline setup, a smaller AI model ships inside the game and runs on your own computer. Nothing is sent anywhere. You type, your PC writes the reply, and the conversation stays on your hard drive.

The strengths are mostly the mirror image of online AI's weak points:

- **No connection needed.** It works on a plane, in a cabin, or with your router unplugged.
- **Nothing leaves your PC.** There's no server on the other end, so there's no log on someone else's machine to worry about.
- **No account and no subscription.** There's no per-message cost, so there's nothing to charge you for after you buy the game.
- **It keeps working.** A game you own today should still talk to you years from now, because it doesn't depend on any service staying online.

And the honest trade-offs:

- **Smaller model.** It has to fit on a normal gaming PC, so it won't be as clever or as wide-ranging as a big online chatbot.
- **It uses your hardware.** The AI shares your PC with the game, so system requirements matter more.

## AI companions in games: which privacy trade-off fits?

Neither setup is wrong. If a game is built around open-ended conversation about anything at all, a big online model can make sense, as long as the developer is clear about what happens to your words.

But a lot of AI companions in games don't need to know everything. They need to stay in character, react to what you just said, and remember it later. For that job, a small model on your own PC does fine, and the privacy question mostly disappears: if nothing is sent, there's nothing to collect.

That's the reasoning behind Demon Rising.

## Why Demon Rising chose offline

In Demon Rising you are the Demon Lord, building an army and conquering a voxel world one road at a time. The battles play out automatically, so most of the game happens in conversation.

When a demon applies to join you, you interview them by typing whatever you like. They open with a high price and hide the one they'd really accept. Some lie about their level or about how things ended with their last master. You haggle, and when you agree, you sign a blood contract with your mouse.

![Signing a blood contract after haggling with a recruit](/shots/sign.webp)

People say odd things to a lying demon. They make threats, bluff about their treasury, or test what happens if they're rude. I didn't want any of that leaving the player's PC, and I didn't want the demons to depend on a server I'd have to keep paying for. So the AI ships with the game and runs fully offline: no internet, no account, no subscription.

The small model is enough because it isn't in charge of the rules. The game itself tracks prices, contracts, loyalty and who betrayed whom. Break a contract and the rest of your army trusts you less, and future recruits ask for a deposit. Underpay your demons and they grumble, steal from you, or leave. The AI's job is to give all of that a voice. If it ever fails to start, the demons fall back to hand-written lines and the run carries on.

Memory is what makes this fun. Demons remember what you promised them, and there's even a "first hero" who remembers you across runs: how many times you've met and how those meetings went.

![The first hero, who remembers you from run to run](/shots/firsthero.webp)

If you'd like to see how an offline AI companion feels in practice, the free demo is the whole first chapter, and you can wishlist the full game on Steam.
