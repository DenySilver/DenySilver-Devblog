---
title: 'Forged Pixel Dungeon v0.1.0-EA: Pre-Release'
date: 2026-11-27T20:00:00+02:00
tags:
  - Forged PD
  - Announcement
  - Devblog
summary: Early pre-release announcement of Forged Pixel Dungeon - a Shattered PD fork with a custom rendering pipeline, dynamic lighting, water reflections, bloom, and Spring Boot leaderboards.
---

Hey everyone! I’ve been working on **Forged Pixel Dungeon**, a fork of Shattered Pixel Dungeon focused on introducing technical, visual, and audio upgrades while keeping the core gameplay and balance completely vanilla.

Right now, there is an early pre-release build up on GitHub, and I’d love to get feedback and bug reports from players to help polish the project into a full release.

> **Transparency Note:** AI assistance was used during development in areas that were tough to wrap my head around at first (all custom sprites and my backend server were built entirely by myself), such as digging through the original game's codebase and figuring out how to structure the render pipeline. Because of that, the code in this early build can be a bit rough around the edges, and there will likely be bugs and crashes — please report anything you run into! My goal is to gradually phase out AI reliance as I get more comfortable with the engine's architecture toward the full release.

## Key Features

* **Dynamic lighting & shader effects** — smooth colored illumination across dungeon levels
* **Water reflections** — real-time character reflections with sine-wave surface ripples
* **Bloom** — selective glow for magic blobs, beams, and light emitters
* **Spatial audio** — directional sound positioning (inspired by Warped PD)
* **Online leaderboards** — built from scratch on a custom Java Spring Boot backend
* **Sandbox mode** — built-in environment for testing and experimenting

### Links & Downloads

* **GitHub Repository:** [DenySilver/forged-pixel-dungeon](https://github.com/DenySilver/forged-pixel-dungeon)
* **Pre-release Build:** [v0.1.0-EA Release](https://github.com/DenySilver/forged-pixel-dungeon/releases/tag/v0.1.0-EA)

***

## Under the Hood: How the Visual Overhaul Works

Since **Noosa** is a lightweight engine that renders all scene objects in a single pass, modifying the final image directly out of the box isn't really possible. To get around this, I built a custom **7-FBO (Frame Buffer Object)** pipeline on top of the standard rendering flow to intercept render outputs before they hit the screen, allowing them to be processed in stages.

Noosa renders the dungeon tiles, mobs, and particles into the primary world buffer.

![](/img/vanilla.png)

Visible character sprites are flipped vertically and drawn into `fboReflection`, allowing the water shader to sample them and create sine-wave ripples on the water's surface.

![](/img/Screenshot_20261127_210747.png)

A lighting grid matching the level's dimensions is calculated on the CPU using **Bresenham line-of-sight** checks instead of the character's native field-of-view blocking parameter. This tiny grid is uploaded to a texture with `GL_LINEAR` filtering so the GPU smoothly upscales it across the entire screen.

![](/img/Screenshot_20261127_210741.png)

Glowing emitters, beams, and magic blobs are drawn into a separate mask buffer.

![](/img/Screenshot_20261127_210751.png)

Pixels below a certain brightness threshold are filtered out, and the remaining bright areas go through a two-pass Gaussian blur via a pair of **ping-pong buffers**.

![](/img/Screenshot_20261127_210755.png)

`SpriteBatch` blends everything together, applying an active post-processing shader if the player has a specific status effect.

{{< compare before="img/vanilla.png" after="img/forged.png" caption="Vanilla Shattered PD vs. Forged PD (Dynamic Lighting, Reflections & Bloom)" >}}

### Technical Hurdles

One of the trickiest hurdles was resolving conflicts between **libGDX's `SpriteBatch`** and **Noosa**. They rely on different OpenGL states, and without resetting those states properly after `SpriteBatch` finishes, Noosa breaks on the next frame.

As for the post-processing shaders, they were taken from **gdx-vfx** and adapted to fit the fork's rendering stages.

***

That’s it for now! For this early build, I mainly want to gather your thoughts on the overall concept: what details you’d love (or hate) to see, what feels annoying, and what really works for you. Thanks for reading!
