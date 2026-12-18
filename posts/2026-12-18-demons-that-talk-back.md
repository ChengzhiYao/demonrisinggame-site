---
title: Demons that talk back: why Demon Rising runs its AI offline
description: How Demon Rising uses a small AI model that runs on your own PC to let demons haggle, lie and sign blood contracts, with no internet and no subscription.
date: 2026-12-18
lang: en
image: /img/contract_en.webp
---
Most games with AI characters send your words to a server somewhere. Demon Rising doesn't. The AI that voices your demons ships with the game and runs offline, on your own PC. No account, no subscription, and nothing you type ever leaves your computer.

I want to explain why I built it that way, and what it actually changes when you play.

## You are the Demon Lord, and you have to hire your army

Demon Rising is a roguelite about building a demon army and conquering a voxel world one road at a time. The battles play themselves. Your job is everything around them: who you hire, what you promise them, how you treat them afterwards.

That's where the AI comes in. When a demon applies to join you, you interview them by typing whatever you want. They open with a high price and keep their real one to themselves. Some of them lie about their level or hide that they betrayed their last master.

![Negotiating with a recruit](/img/haggle_en.webp)

## Haggle, then sign in blood

You can say things like "I'll give you 40 souls in two days" and the demon treats it as a real offer. They might accept, push back, or ask for collateral. Once you agree, a parchment contract comes up: the terms, a guarantee of what happens if you don't pay, their signature, and a blank line for yours. You sign it with your own mouse.

![Signing a blood contract](/img/contract_en.webp)

Break the contract and they leave, the rest of your army trusts you less, and word gets around: the next recruits will ask for a deposit first.

## Why offline?

Three reasons.

- **It just works.** No servers to go down, no queue, no "AI service unavailable" five years from now. If you own the game, you own the whole thing.
- **It's private.** What you say to your demons stays on your machine.
- **It's free to keep running.** No per-message costs means no subscription, and no reason to cut the AI out later.

The trade-off is that the model has to be small enough to run on a normal gaming PC, so it can't be a genius. That's fine. Demons don't need to write essays. They need to sound like themselves, react to what you just said, and remember it. Everything important (prices, loyalty, who betrayed whom) is tracked by the game itself, and the AI only gives it a voice. If the model ever fails to start, every conversation falls back to hand-written lines, so the game never breaks.

## Memory is the point

The best moments come from demons remembering. Underpay someone and they grumble at the next council. Catch an applicant lying and the interviewer remembers that too. And there's one hero who remembers you across runs: how many times you've met, who won, and how she feels about it.

## Try it

The free demo is the whole first chapter. If talking your way into (and out of) blood contracts sounds like your kind of game, give it a try, and wishlist the full game if you'd like to follow along.
