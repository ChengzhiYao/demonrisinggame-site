---
title: Building an offline AI game: the game keeps the rules, the AI just talks
description: A devlog on building an offline AI game: why Demon Rising keeps prices, lies and loyalty in the game's rules, and lets the AI only give demons a voice.
date: 2026-12-25
lang: en
image: /shots/recruit.webp
---
When I started making Demon Rising as an offline AI game, the hardest question wasn't technical. It was a design question: what should the AI be allowed to decide? My answer ended up shaping the whole game. The rules live in the game. The AI only talks.

This post explains that decision, why it matters for a game whose AI runs on your own PC with no internet, and what it looks like when you actually play.

## The problem with letting the AI run things

Demon Rising is a roguelite where you play the Demon Lord. You build a demon army, march across a voxel world one road at a time, and watch auto-battles play out with close-ups, slow motion and finishers. Between battles, you hire demons by interviewing them. You type whatever you want, and they answer in character.

The tempting design is to let the AI handle everything in those conversations. The demon decides its price, decides whether it trusts you, decides whether your offer is fair. It sounds great until you think about what that means in a game.

A character that invents its own facts can contradict itself. It can agree to a deal that breaks the economy. It can forget it lied to you two minutes ago. It can be talked into anything by a player who types the right sentence. That's fine in a chat toy, but in a roguelite, where every run needs fair stakes, it falls apart quickly.

It also matters more in an offline AI game. The AI has to run on a normal gaming PC, alongside everything else the game is doing. A small model can sound like a character very well. Asking it to also be the referee, the bookkeeper and the memory of the whole run is too much.

## How the split works in an offline AI game

So I split the job in two.

**The game decides the facts.** Every applicant has a real level, a real reason for leaving their last master, and a real lowest price, all set by the game before you say a word. Whether they're lying on their résumé is decided by the game too. Contracts, debts, trust and loyalty are numbers the game tracks, not things the AI remembers on its own.

**The AI gives those facts a voice.** It knows who the demon is and what the demon is trying to get out of you, and it turns that into lines that react to what you just typed. A proud warrior opens high and brags. A nervous one dodges the question about their past. The words change every time, but the truth underneath doesn't.

![An interview in the recruitment office](/shots/recruit.webp)

You can see this in the interview screen. On the left is a résumé check: level, why they left, last pay. Next to each line is a "call them out" button. When you call out a lie, the game checks it against the real answer. The AI doesn't get to decide whether you caught them. It only decides how the demon reacts when you do: embarrassed, defensive, or pretending it was a joke.

Haggling works the same way. You can type terms like "10 now, 20 in three days," and the game reads them as an offer. Whether the demon accepts depends on its real price and how much it trusts you. The AI's job is to make the yes or no sound like that particular demon.

## What this gives the player

This split is the reason the strange moments in Demon Rising feel fair instead of random.

- **Lies are real.** When a demon claims to be stronger than it is, that's a fact you can uncover, not just flavour text.
- **Deals hold.** Once you sign the blood contract with your mouse, the terms are locked. Break it and the rest of your army trusts you less, and future recruits start asking for deposits. The game remembers, even if you'd like it to forget.
- **Consequences carry over.** Underpaid demons grumble, steal from you, or walk out. When your demons argue in a council, they argue about things that actually happened in your run.
- **You can't sweet-talk the rules.** Typing "you work for free now" doesn't make it true. The demon will tell you what it thinks of that offer, in its own words.

It also made one more thing possible: a hero who remembers you across runs. Because memory is something the game keeps, she can bring up how many times you've met and who won, and the AI just gives that history a voice.

## When the AI doesn't start

Because the rules don't depend on the AI, the game doesn't break when the AI isn't there. If the model fails to start on someone's PC, every conversation switches to hand-written lines. In the screenshot above, the small note above the text box says exactly that: the local AI isn't running, so it's using pre-written lines for now.

You lose some variety. You don't lose the game. Interviews still happen, lies can still be called out, contracts still get signed, and the run carries on. That was important to me. An offline AI game should keep working on a plane, in a cabin, or ten years from now, and it shouldn't fall over if one part has a bad day.

It also keeps things private in a simple way. Nothing you type is sent anywhere. There's no account and no subscription. What you say to a lying demon stays on your PC.

## Small AI, clear job

I don't think every game with AI characters needs this exact design. But for a small offline AI game made by one designer, giving the AI one clear job made everything else easier: balancing, testing, and above all making the demons feel like they mean what they say.

If you'd like to try interviewing a few liars yourself, the free demo covers the whole first chapter, and you can wishlist the full game on Steam to follow along.
