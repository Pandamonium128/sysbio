# FGF Loop Extension: Project Overview

This is a plain-language guide to what we're building and why. No biology or coding background needed.

Extended from the SysMechBioLab Fibroblast Signaling Network Model (Rogers & Richardson 2022):
https://github.com/SysMechBioLab/Fibroblast_Signaling_Network_Model

---

## The big picture

After a **heart attack** (myocardial infarction, MI), heart muscle dies and is replaced by scar tissue. The cells that build and remodel that scar are **cardiac fibroblasts**. Too little remodeling and the heart wall can weaken or rupture. Too much and the heart stiffens (**fibrosis**).

Fibroblasts decide what to do by reading chemical signals around them. Inside the cell, those signals pass through a chain of proteins, a bit like a relay race, until they reach the nucleus and switch genes on or off.

**The lab's model** is a computer simulation of that relay network: 109 proteins and about 170 connections, built from published experiments. You give it inputs (hormones, stretch, inflammation) and it predicts the cell's outputs (scar proteins, enzymes).

**Our project** adds one thing the lab's model doesn't have: a **growth factor called FGF2**, which the cell can make and then respond to itself.

---

## What we're adding: a feedback loop

Most signals come from outside the cell. FGF2 is different: the fibroblast **makes FGF2, releases it, and then responds to its own FGF2**. That's called an **autocrine loop**.

It works like a microphone held near its own speaker: the output feeds back into the input and can amplify itself.

```
 Hormone (AngII) ──► Receptor (AT1R) ──► Relay chain (Ras → Raf → MEK1 → ERK)
                                               ▲                    │
                                               │                    ▼
                         FGF2 receptor (FGFR) ◄── FGF2 ◄── Gene switch (AP-1)
                                                                    │
                                                                    ▼
                                                     Output: MMP2 (scar-remodeling enzyme)
```

- **AngII** (angiotensin II) is a hormone that rises after a heart attack. It starts the chain.
- **ERK** is the key relay protein. When it's active, it switches on **AP-1**, a gene switch.
- **AP-1** turns on **MMP2** (an enzyme that breaks down and remodels tissue) and, in our version, **FGF2**.
- **FGF2** goes back to the cell's **FGFR** receptor, which reactivates ERK. The loop closes there.

---

## Why our additions are defensible

We're adding **2 proteins and 4 connections**, and every one copies a pattern the lab already published.

The lab's model already has a loop with the same structure, using a molecule called **endothelin-1 (ET-1)**: the cell makes ET-1, which feeds back and boosts ERK. We built FGF2 the same way, with the same settings:

| What we add | Copies this existing lab rule |
|---|---|
| FGF2 can come from outside (for experiments) | ET-1 can come from outside |
| AP-1 → FGF2 (cell makes FGF2) | AP-1 → ET-1 |
| FGF2 → FGFR (FGF2 binds its receptor) | ET-1 → its receptor |
| FGFR → Grb2 → Ras (rejoins the relay chain) | Grb2 → Ras already exists in the lab model |

We **don't invent new parameter values**. The lab used the same standard settings for every connection, and we use those too.

---

## Brakes: why the loop doesn't run away

A loop that only amplifies would max out and stay stuck on. The model already has two brakes:

1. **ERK slows its own activation.** Active ERK turns down the step before it (MEK1). It's built into the lab's model.
2. **A second receptor, AT2R, pushes back.** AngII activates two receptors. **AT1R** is the "go" receptor and **AT2R** is a partial "slow down" receptor. Both are active at the same time, and the balance between them matters.

---

## The heart-attack timeline

After a heart attack, the balance of signals changes over weeks. We don't add new connections for this. We **turn existing dials** to represent each phase:

| Phase | Roughly when | What changes |
|---|---|---|
| Inflammatory | Days 0–3 | High inflammation, more AT1R ("go") |
| Proliferative | Days 4–14 | Highest AngII and AT1R; scar building starts |
| Maturation / scar | Weeks 2+ | AT2R ("slow down") rises |

We run the same model once per phase and compare.

---

## Questions we're asking

1. **Does the FGF2 loop switch on** after AngII stimulation, and does it boost MMP2?
2. **Does it keep itself going** after the hormone signal is removed? That could help explain why scarring sometimes doesn't stop.
3. **Does the later rise in AT2R switch the loop off?**
4. **What does a common heart drug do?** ARBs (like losartan) block AT1R and are standard care after a heart attack.

## Why it matters

- The proteins in this loop are **already drug targets**: AT1R (heart drugs), FGFR (an approved anti-fibrosis drug and several cancer drugs), and the ERK chain (cancer drugs).
- Drugs that blocked MMPs directly **failed** in heart-attack trials. Our model asks whether acting **earlier in the chain**, on the loop, could work better.

---

## Where we are now: Step 3, switching the loop on

**Step 1 (done):** We ran the lab's original model on our computers and saved the result. That is our **baseline**, the "before" picture everything else is compared to.

**Step 2 (done):** We added FGF2 and its receptor FGFR to the model, along with the 4 connections in the table above. But we set the strength of each new connection to **zero**, so the loop is built but switched off.

Why add something and then switch it off? It's like installing a new light with its switch in the off position, then checking that nothing else in the house changed. With the loop off, the model should give the **same answers as the lab's original**. A test script checks this automatically. If the answers match, we know we didn't break anything by accident.

This is what keeps the project focused on **one question**. The rest of the lab's network stays exactly as published. Later, when we turn the loop on, any difference in the results comes from the FGF2 loop alone.

**Step 3 (now):** We switched the loop on and compared "loop on" against "loop off," at rest and with the heart-attack hormone AngII added.

What we found so far:
- **AngII turns the loop on.** With AngII, the cell makes almost 4 times as much FGF2 as at rest.
- **The loop boosts the response, but only a little.** The scar-remodeling enzyme MMP2 goes up about 5% with the loop on. The relay protein ERK goes up about 3%.
- **The loop raises collagen about 10%,** twice its effect on MMP2. MMP2 releases the active form of TGF-beta, the main signal for collagen, so the loop reaches collagen through MMP2.
- **At rest, the loop does almost nothing.**

So far the loop acts like a small volume boost, not a runaway amplifier. The model's built-in brakes (see above) are one likely reason. Details and the graph are in `NOTEBOOK.md`.

**Next (Step 4):** Run the heart-attack phases (inflammatory, proliferative, scar), and test the ARB drug, to see if the loop matters more at some stages.

---

## How the model works (no math needed)

- Each protein has an **activity level from 0 (off) to 1 (fully on)**.
- Each connection says "A turns on B" or "A turns off B," with a strength.
- The computer steps forward in time and updates every protein based on its inputs, until things settle.
- This is called a **logic-based ODE model**. It's the same method the lab used, so our results compare directly with theirs.

---

## What's in this folder

| File | What it is |
|---|---|
| `README.md` | This overview |
| `NOTEBOOK.md` | Dated lab notebook: what we ran, what we found |
| `snm_1_1_rev4.py`, `snm_1_1_rev4_params.py` | Our copy of the lab's Python model (FGF2 additions coming in Step 2) |
| `snm_1_1_rev4_run.py` | Script that runs the model and makes the plots |
| `results/` | Saved outputs, one folder per scenario (`baseline/` so far) |

The lab's original files (in `data/`, `utils/` and the other folders) are left untouched.

---

## Glossary

| Term | Plain meaning |
|---|---|
| Fibroblast | Cell that builds and remodels tissue and scar |
| Myocardial infarction (MI) | Heart attack |
| Fibrosis | Excess scar tissue that stiffens an organ |
| Receptor | A protein on the cell surface that detects a signal |
| AngII | Angiotensin II, a hormone that rises after a heart attack |
| AT1R / AT2R | The two receptors for AngII: "go" and "slow down" |
| ERK | A central relay protein; when on, it drives growth and remodeling genes |
| AP-1 | A gene switch in the nucleus |
| FGF2 / FGFR | A growth factor and its receptor |
| Grb2 | Adapter protein that connects activated receptors to the Ras relay chain |
| MMP2 | An enzyme that breaks down and remodels tissue (our main output) |
| Autocrine loop | A cell responding to a signal it made itself |
| ARB | Angiotensin receptor blocker, a heart drug that blocks AT1R |
