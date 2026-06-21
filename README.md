# 💘 Chemistry Planner 🧪

**Plan a date two people will actually both enjoy — not just the one who picked the restaurant.**

Built with [Codeplain.ai](https://codeplain.ai) · Python · Flask · OpenAI (optional) · Hackathon MVP

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Solution](#solution)
3. [User Journey](#user-journey)
4. [Key Features](#key-features)
5. [Architecture](#architecture)
6. [Tech Stack](#tech-stack)
7. [How Codeplain Was Used](#how-codeplain-was-used)
8. [Installation](#installation)
9. [Running Locally](#running-locally)
10. [Future Roadmap](#future-roadmap)
11. [Screenshots](#screenshots)
12. [Demo](#demo)
13. [Why This Could Become a Real Business](#why-this-could-become-a-real-business)

---

## Problem Statement

Planning a date is a two-person problem that almost every tool treats as a one-person problem.

Today, it usually goes one of two ways: one partner does all the work — picking a restaurant, an activity, a vibe — based on their own taste, and hopes the other person likes it. Or the planning turns into a slow back-and-forth over text: *"I don't know, what do you want to do?"* Generic "things to do nearby" apps, Pinterest boards, and even a one-off ChatGPT prompt all optimize for a single person's preferences. None of them actually reconcile **two different people's** tastes, budgets, energy levels, dietary needs, and dealbreakers into a single plan both sides are genuinely excited about.

The result is predictable: lopsided dates, decision fatigue, and a missed opportunity to make the *planning itself* feel like part of the romance instead of a chore.

## Solution

**Chemistry Planner turns date planning into a lightweight, two-person handshake.**

One person (the **Initiator**) describes what they're looking for — location, vibe, budget, interests, dietary needs, how far they're willing to travel — and gets a one-tap shareable invite link. No account, no app download. Their **Partner** opens the link, answers the same set of questions about themselves in under a minute, and submits.

Chemistry Planner then automatically reconciles both sets of preferences: it finds shared interests, flags genuine conflicts (budget gaps, mismatched vibes, dietary needs), and generates a **Preference Match Score**, a **Chemistry Score**, and a named **Couple Persona** — before producing a complete itinerary with a primary plan *and* a weather-safe backup plan, each with a theme, a personalized narrative, and a plain-English explanation of why every stop fits *both* people.

Nobody unilaterally decides. Nobody has to keep texting "idk, you pick."

## User Journey

The app is a single, four-step flow — visualized on every page by a progress tracker so both people always know where they are.

1. **Create Request** — The Initiator fills out one form: name, location, date/time, duration, interests, vibe, activity level, dietary needs, travel range, things to avoid, the occasion ("the why"), and a budget. Submitting generates a unique, shareable invite link — nothing to install, nothing to log into.
2. **Partner Input** — The Partner opens the link and sees friendly context ("Alex is planning a *relaxed* date in London for an anniversary!") before filling out the **same comparable set of questions** about their own preferences.
3. **Preference Match** — Both preference sets are reconciled instantly: shared interests are highlighted, real conflicts are surfaced honestly (not hidden), and a Compatibility Score, Chemistry Score, and Couple Persona are generated.
4. **Final Plan** — A complete itinerary appears: a date theme, a personalized story of how the date flows from stop to stop, 3+ concrete activities with costs and travel estimates, a "why this plan works" explanation, and a one-tap copy-to-clipboard summary that's ready to paste into a text thread.

## Key Features

- 🤝 **True two-sided preference reconciliation** — not a recommendation engine for one person, a *matching* engine for two.
- 📊 **Preference Match Score & Chemistry Score** — quantifies both logistical compatibility and emotional/vibe fit.
- 🎭 **Couple Persona & Date Theme** — turns a list of venues into a framed, memorable experience ("The Balanced Culture Vultures").
- 🔗 **Zero-friction sharing** — one invite link, no accounts, no login, works for both the Initiator and the Partner.
- ☔ **Primary plan + weather-safe backup plan** — every date has a fallback, generated from the same shared preferences.
- 🧠 **Optional LLM enhancement with a safe rule-based fallback** — when an API key is configured, an OpenAI-compatible model writes richer theme/narrative/copy; when it isn't (or the call fails for *any* reason — no key, network error, malformed response), the app instantly and silently falls back to deterministic, rule-based copy. The demo never breaks because of a flaky API call.
- ✅ **Honest conflict detection** — genuine mismatches (budget, vibe, dietary, travel) are surfaced and explained, not glossed over; "no restrictions" is explicitly modeled so it never falsely registers as a conflict.
- 🪜 **Visual progress tracker** — both people always know whether they're on step 1 or step 4.
- 📋 **Copy-friendly shareable summary** — the final plan, score, and persona are formatted for pasting straight into a chat.
- 💬 **Friendly, specific validation** — form errors read like a helpful friend, not a stack trace.

## Architecture

Chemistry Planner is a small, deliberately layered Flask app — each concern lives in its own module so the planning logic can evolve (or be swapped for real APIs) without touching the web layer.

```
┌──────────────────────────────────────────────────────────────────┐
│  Browser / Templates (Jinja2 + vanilla JS)                       │
│  index → share → partner_input → match_summary → itinerary       │
└────────────────────────────────┬────────────────────────────────┘
                                 │  Flask routes
                                 ▼
┌──────────────────────────────────────────────────────────────────┐
│  app.py — routing only (no business logic)                       │
└────────────────────────────────┬────────────────────────────────┘
                                 ▼
┌──────────────────────────────────────────────────────────────────┐
│  services.py — ValidationService + DatePlanningService            │
│  (the only "brain" app.py talks to; orchestrates everything below)│
└──────────────┬───────────────────────────┬───────────────────────┘
               ▼                           ▼
   logic_preference.py             logic_itinerary.py
   PreferenceAnalyzer              ItineraryGenerator
   • shared interests              • primary + backup DatePlan
   • conflict detection                      │
   • match & chemistry scores                ├─► itinerary_engine.py
   • SharedPreferenceProfile                  │    (activity assembly, cost
                                              │     split, transition notes)
                                              ├─► itinerary_utils.py
                                              │    (weather logic, candidate
                                              │     scoring, travel estimates)
                                              ├─► logic_narrative.py
                                              │    (rule-based theme, persona,
                                              │     narrative — always available)
                                              └─► llm_service.py  [optional]
                                                   (OpenAI-compatible enhancement;
                                                    overwrites copy only on a
                                                    validated success, else no-ops)

   models.py — plain dataclasses shared by every layer above
   mock_data.py — weather / places / events, designed to be swapped for real APIs
```

## Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Backend | Python 3.9+, Flask 3.0 | Fast to scaffold, easy for judges to read in 5 minutes |
| Templating | Jinja2, server-rendered HTML | No build step, no bundler — clone and run |
| Frontend | Vanilla HTML/CSS/JS | Zero framework overhead for a hackathon timeline |
| AI layer | OpenAI Python SDK (`openai>=1.0.0`) | Optional, swappable for any OpenAI-compatible endpoint |
| Storage | In-memory (per-process dict) | Right-sized for an MVP demo; swappable for a real DB (see roadmap) |
| Spec/codegen | [Codeplain.ai](https://codeplain.ai) | Spec-first generation of the initial architecture and modules |

No database, no auth provider, no deployment pipeline yet — intentionally, to maximize iteration speed for the hackathon window. See [Future Roadmap](#future-roadmap).

## How Codeplain Was Used

Chemistry Planner was built **spec-first**. Before any code existed, the entire product was written as a structured natural-language spec (`chemistry-planner.plain`) with two parts:

**Definitions** — every domain concept the app needs, written as plain-English entities:

```text
- :App: is a web application called Chemistry Planner.
- :Initiator: is the person who starts the date planning request.
- :Partner: is the other person invited to provide preferences.
- :SharedPreferenceProfile: combines preferences from :Initiator: and :Partner:.
- :PreferenceMatchScore: is a score from 0 to 100 showing how easy it is to
  satisfy both users' preferences.
- :ChemistryScore: is a score from 0 to 100 showing how memorable and
  emotionally suitable :DatePlan: is.
- :LLMService: is an optional OpenAI-compatible service that generates
  personalized date plans.
```

**Functionalities** — dozens of `:App: should ...` requirements, plus an explicit **implementation reqs** block instructing Codeplain to use Python, keep mock data and recommendation logic in separate modules, keep preference analysis separate from itinerary generation, require no login for the MVP, and stay structured for *future* integration with real weather, maps, places, events, and LLM APIs.

Codeplain rendered this spec **functionality by functionality**, generating and automatically refactoring the codebase after each one — `models.py`, `services.py`, the preference/itinerary logic split, and the first set of templates all came directly out of this process, establishing the exact module boundaries described in the architecture diagram above. Generation was capped mid-way through the spec by the platform's free-tier rendering credit limit, after the first 13 functionalities (core request capture, validation, the partner-invite flow, and preference matching) had been rendered.

The remaining functionalities already defined in the same spec — `:LLMService:`, `:PlanningProgressTracker:`, `:CompatibilityDashboard:`, `:ShareableDateSummary:`, the weather-safe backup plan, the Couple Persona, and the demo-polish requirements — were then implemented by hand, **inside the exact architecture Codeplain had already established**, rather than bolted on separately. The spec file remains the source of truth for what the app is supposed to do; the codebase is the fulfillment of it.

## Installation

```bash
git clone <this-repo-url>
cd chemistry-planner/dist
pip3 install -r requirements.txt
```

That's it — no database setup, no migrations, no `.env` parsing required (configuration is read directly from environment variables, see below).

## Running Locally

```bash
cd chemistry-planner/dist
python3 app.py
```

Then open **http://127.0.0.1:5000** in your browser.

By default the app runs with deterministic, rule-based narrative generation — no external API calls, no key required. To enable richer LLM-generated copy (theme, narrative, "why this plan," activity explanations), set an API key before starting the server:

```bash
export OPENAI_API_KEY="sk-...your-key..."
# or, if you'd rather not reuse a generic OpenAI key:
export CHEMISTRY_LLM_API_KEY="sk-...your-key..."

# optional — defaults to gpt-4o-mini
export CHEMISTRY_LLM_MODEL="gpt-4o-mini"

python3 app.py
```

If the key is missing, the package isn't installed, or the API call fails for any reason, the app falls back to its rule-based copy automatically — the demo is never at the mercy of network conditions.

## Future Roadmap

The original spec explicitly calls for future integration with weather, maps, places, event, and LLM APIs. LLM integration is done — here's what's next:

- [ ] **Real weather, places, and events APIs** — replace `mock_data.py` with live data (OpenWeather, Google Places, Eventbrite/Ticketmaster) behind the same `itinerary_utils` interface.
- [ ] **Persistent storage & accounts** — move off the in-memory dict so date requests survive a restart; lightweight auth for returning users.
- [ ] **Real invite delivery** — SMS/email send instead of copy-paste, with read receipts ("your partner viewed this").
- [ ] **Calendar integration** — one-click "Add to Calendar" for the final plan, including the backup plan as an alternate event.
- [ ] **Booking & reservations** — turn "Why This Plan Works" into "Reserve This Plan" via OpenTable/Resy/Eventbrite affiliate booking.
- [ ] **Group hangouts mode** — extend the two-person reconciliation engine to 3+ friends planning a hangout, not just a romantic date.
- [ ] **Post-date feedback loop** — let both people rate the actual date, and feed that back into future recommendations for that couple.
- [ ] **Native mobile app** — the current server-rendered flow maps cleanly onto a mobile-first redesign.

## Screenshots

| Step | Preview |
|---|---|
| 1. Create Request | ![Create Request](docs/screenshots/01-create-request.png) |
| 2. Share Invite | ![Share Invite](docs/screenshots/02-share-invite.png) |
| 3. Partner Input | ![Partner Input](docs/screenshots/03-partner-input.png) |
| 4. Preference Match | ![Preference Match](docs/screenshots/04-preference-match.png) |
| 5. Final Itinerary | ![Final Itinerary](docs/screenshots/05-itinerary.png) |

## Demo

**Live demo:** _add a deployed URL here once hosted_
**Demo video:** _add a Loom/YouTube link here_

### 90-second judge walkthrough

1. Open the app and create a request as "Alex" planning a relaxed catch-up in your city.
2. Copy the generated invite link and open it in a second tab/incognito window as "Sam."
3. Fill out Sam's preferences (try overlapping a couple of interests with Alex's).
4. Land on the Preference Match page — point out the Match Score, Chemistry Score, and Couple Persona.
5. Click through to the Final Plan — call out the date theme, the personalized narrative, the per-activity "why it fits," and the weather-safe backup plan.
6. Hit "Copy Plan to Clipboard" to show the demo-ready, paste-anywhere summary.

## Why This Could Become a Real Business

Romantic relationships are one of the largest and most durable categories of consumer spend — dating apps, restaurants, events, and travel all sit downstream of one recurring decision: *what are we actually going to do together?* Every major dating app's hardest problem isn't matching people, it's keeping them engaged **after** the match — and the single biggest point of friction in that gap is exactly the problem Chemistry Planner solves: turning "we matched" into "we had a great time."

**The wedge:** a focused, two-sided preference-reconciliation engine that's genuinely better than "one person picks" or "ask ChatGPT," because it's the only approach that actually asks *both* people and shows its reasoning.

**The expansion paths:**
- **B2C subscription** — richer LLM-personalized plans, unlimited backup plans, calendar/booking integration, and a saved history of past dates as a premium tier above the free core flow.
- **B2B2C licensing** — dating apps (Hinge, Bumble, Tinder) and event platforms have a direct incentive to license a "plan the date" feature: it's a proven lever for post-match retention, and it's exactly the kind of feature that's expensive to build in-house but cheap to integrate as a drop-in module.
- **Affiliate & booking revenue** — once a plan is generated, turning "Why This Plan Works" into a one-click reservation (restaurants, events, experiences) creates a natural, non-intrusive affiliate revenue stream at the moment of highest purchase intent.
- **Adjacent markets** — the same two-(or-more)-sided reconciliation engine generalizes past romance: friend hangouts, family outings, team offsites, and travel-companion planning all share the same core problem of "multiple people, competing preferences, one shared plan."

**The technical moat:** the spec-first, Codeplain-driven architecture means the core matching and itinerary logic is cleanly modular by design, not by accident — every new data source (real places, real weather, real booking APIs) slots into an interface that was deliberately kept separate from day one, and the LLM layer was built to degrade gracefully rather than become a single point of failure. That's a fast, defensible foundation to build a real product on top of, not just a hackathon demo.
