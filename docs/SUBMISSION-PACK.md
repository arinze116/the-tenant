# Submission pack: The Tenant (DO NOT POST UNTIL ARINZE SAYS YES)

Deadline: midnight PST Sun 29 Nov 2026 = Mon 30 Nov 09:00 WAT.
Form: the Google Form linked from https://fly.io/hacksgiving/ ("Submit" link).
Prizes: Grand $2,500 · Second $1,500 · Weird Uncle $1,000.

## Form fields (ready to paste)
- **Code link:** https://github.com/arinze116/the-tenant
- **Demo link:** <Sprite URL once deployed> + video: `docs/demo/the-tenant-demo.mp4` (33s local cut, frame-verified 2026-11-28; re-record on the Sprite after deploy for the final version)
- **Description:** The Tenant is a personal agent that lives on a Fly Sprite and has to earn the rent on its own computer. It wakes, checks its rent ledger (Free-plan compute cost vs value found), hunts hackathons and bounties through the Apify Sprites connector, remembers every find and every correction it is taught through the Pinecone Sprites connector, files one ranked brief on its dashboard, and goes back to sleep. No API keys live on the Sprite: both services run through the Sprites connector gateway.
- **Agent used:** Muse

## Social post (X, ready to paste)
I built an agent that has to pay rent.

The Tenant lives on a @flydotio Sprite: its own little Linux computer. It wakes up, checks what its rent is, then goes to work: hunting hackathons and bounties through the Apify connector, remembering every lesson in Pinecone, filing one ranked brief, and going back to sleep.

If it does not find money, it does not cover rent. So it finds money.

An agent that lives on a Fly Sprite and pays rent by finding me money. #Hacksgiving

[demo video attached]

## Demo video script (60-75s, real screen capture only)
- 0-2s HOOK: dashboard close on the rent ledger: "Rent accrued" ticking, status flips SLEEPING -> AWAKE. Caption: "This agent pays rent on its own computer."
- 2-15s: click "Wake the Tenant". Status: WORKING. Voice/text: it is hunting through the Apify connector right now; no keys on this box.
- 15-35s: brief files itself: ranked finds with prize pools and reasons. Rent status flips to RENT COVERED, value found counter lands.
- 35-55s: teach it a correction in the modal ("Never rank Pico: not open to Nigeria"), run again, show memory mode: Pinecone connector.
- 55-70s: status flips to SLEEPING. Caption: "It sleeps for free. It wakes to work. The Tenant, on a Fly Sprite."
- Audio: bed at -14 LUFS if narrated; no static holds over 4s; real cursor, real clicks only (motion-video-production skill standard).

## His-only blockers (for the main chat)
1. Fly.io account: NO card needed to start ($1 credit, 7 days, no card: docs.fly.io/about/free-plan, verified 2026-11-28). But signup itself needs Arinze: `sprite login` opens a browser approval, or auth.md email link + code. ~2 minutes of his time unlocks deploy.
2. Apify free account + API token, pasted by him into the Fly Connectors dashboard (never into chat/repo).
3. Pinecone free account + API key, same dashboard paste; create index tenant-memory (384, cosine) in Pinecone console.
4. Final YES before the social post and the form go out.
