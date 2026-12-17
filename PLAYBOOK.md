# One Small Act — Production Playbook (v1, 2026-11-23)

Channel: One Small Act (@OneSmallAct2026). Heartwarming TRUE stories (Chicken Soup for the Soul style), told as 2D stick-figure animated dramas: narrator + characters with their own voices. English, global audience, warm and calm but hooky.
Reference episode: "They Returned His Lost Ring... Dressed as Hobbits" (render source in hobbit/out/src, reusable engine).

## FORMAT DECISION (2026-11-23): Shorts only
Owner's call: make only YouTube Shorts (9:16, under 60 s) until the channel gains subscribers; long videos return later.
- GROWTH RULES (2026-11-24, from channel data: the only hit so far — 1.4k views — was "His leg snapped mid-race… then his dad", an iconic, already-famous true moment; obscure local news Shorts got single-digit views):
  - Alternate story sources: odd days = iconic/evergreen true moments many people half-remember (sport, history, famous kindness moments, any year); even days = recent viral news. Same fact rules apply (credible sources, nothing invented).
  - Length 30–45 s (~80–110 spoken words). Shorter = higher completion and replays, which drive Shorts reach.
  - First 1 s: start at the most dramatic moment + a 3–6-word on-screen hook text at the top (e.g. "HIS LEG SNAPPED MID-RACE…"), shown for ~2 s. No scene-setting before the conflict.
  - Title = the hook as a cliffhanger ("His leg snapped mid-race… then his dad…" pattern). Keep it honest.
  - Ending loops into the opening line; no outro.
  - Description ends with one question to spark comments (e.g. "Would you have stopped?").
- Script: hook in the first 1–2 s (no slow intro), 2–4 short character lines.
- 1080x1920; no end card; last beat should loop into the first.
- Captions (owner feedback 2026-11-23: big centred captions were distracting): small-to-medium bold text in the lower third (~74% height, never in the bottom 20%), max ~760 px wide, 3–5 words per chunk, must not cover faces or the main action.
- Mix ~-14 LUFS. Credits per Short: ~1,000 voice + music reused from the library.
Sections below describe the long-form defaults; apply them scaled down to this format.

## Pipeline (one agent, sequential)
1. Find story → 2. Fact sheet → 3. Drama script → 4. Voices + music → 5. Render (reuse engine) → 6. QC checklist → 7. Deliver video + thumbnail + upload text.

## 1. Story rules
- Real, recent (last ~3 months), covered by ≥1 credible outlet; ideally 2+. Open the pages and check dates.
- Needs: a hook, a struggle/turning point, an emotional payoff, 2–4 speaking characters.
- Universal, not region-locked.
- NEVER: anything tied to Nazis, Jewish topics, Israel or Palestine. Avoid graphic violence, abuse, suicide, crime victims, or minors in sensitive situations.
- Don't repeat a story already used (keep a used-stories list).

## 2. Fact sheet
- Every fact with a source URL. Flag disagreements between sources and leave disputed details out.
- Never invent names, dates, weekdays, places. Unknown name → use a role ("the second friend").
- Reported quotes used verbatim (under 15 words each).

## 3. Script
- Length: ~2:30–3:00 spoken (330–400 words). Cold-open hook in first 8 s (start at the most intriguing moment, then "go back").
- Mostly narrator; 6–10 character lines at emotional peaks. Dramatised dialogue must stay faithful to facts.
- eleven_v4 audio tags in [brackets]: 1–3 per line ([softly], [excited], [voice breaking], [laughs], [whispering], [pause], [sighs]).
- Close: one reflective line tying to "one small act" + "If this made you smile, share it with someone who needs it today."
- IP care: no film/book quotes, no copyrighted music imitation, generic costumes, no logos.

## 4. Voices & music (ElevenLabs, model eleven_v4)
- Narrator: Jessica — cgSgspJ2msm6clMCkdW9 (young, warm, playful American female).
- Cast every character by age/gender/accent so voices contrast clearly (old man ≠ young man ≠ narrator). Pick from creative_list_voices; never invent IDs.
  Used before: Irish man eyuCA3LWMylRajljTeOo · Irish woman 1OYA2kgM85gF2eGN8HEp · Italian men TdLuijcBD0rt4beD354g, KlyEVp7Cr4uWil0rM5Lq, kVHl2v7Y1yGWEyAY48K9 · teen boy UgMQ92GJ3C3bUAtHUKyd · old gravelly man Q4oILuo4P8VeXtE6FMLI · calm elderly man k11eEqQB8mytYnx5Rg6O.
- One generation per line (generations_count 1). Never re-run a call to retry — it charges again.
- Download from elevenlabsusercontent.com (allowed domain), loudnorm each line to -16 LUFS, join with short pauses, write timing.json.
- Music: ElevenLabs Music (eleven_music_v2_5, instrumental), from the channel music library once built (warm / tense / joyful / bittersweet / folk). Bed ~-24 LUFS, ducked ~6 dB under speech. Code-made SFX are fine.
- Credit guide: voices ~2,500 credits per 3-min drama; one 3-min music track ~2,600.
- Commercial use needs a paid ElevenLabs plan (Starter or above). Free-plan audio = test only, no monetisation.

## 5. Render
- Reuse the engine (Python + skia-python): rig.py characters, sets.py, scenes.py shot list, analysis.py subtitles/mouths, audio.py mix, render.py, run_render.sh.
- 1920x1080, 30 fps, H.264 yuv420p, -preset veryfast, AAC 192k 48 kHz.
- Every line gets a staged moment; speaking character in frame with mouth moving; camera motion on every shot (no static >4 s).
- Burned subtitles (Poppins Bold, outline, max 2 lines, tint per speaker).
- "Based on a true story · dramatised" top-left for first 4 s.
- End card: "One Small Act" over sunset river.
- Thumbnail 1280x720: key moment, big 2–3 word text, high contrast, expressive face.

## 6. QC checklist (manager pass — must all be true before delivery)
- [ ] Every fact on screen/in narration traceable to the fact sheet; no invented dates/names/text on props (phones, calendars, signs).
- [ ] ≥30 frames reviewed across the video incl. hook, climax, end card, every render join.
- [ ] Mouths move on speech; nobody cut off at frame edge; no floating/overlapping elements; subtitles readable and in sync.
- [ ] Full decode with no errors; video and audio durations match.
- [ ] Final mix ~-14 LUFS integrated (Shorts), true peak < -1.5 dBFS, voice clearly above music.
- [ ] Nothing from the banned-topics list; IP care respected.

## 7. Delivery
Send MP4 + thumbnail + ready-to-paste: title (<60 chars, curious, honest), description (says "based on a true story, dramatised", credits outlets by name), 5 hashtags incl. #OneSmallAct #TrueStory.
Owner uploads manually.

## Used stories
- 2026-11 — Patrick Mohr's wedding ring found by three Italian friends who returned it dressed as hobbits (GNN 23 Oct 2026, IBTimes 11 Nov 2026).
- 2026-11 — "The Wrong Turn": Casey's GPS wrong turn led him to the Burke foster family's house fire near Lyerly, GA; all 14 got out (WRCB/CNN Newsource 22 Oct 2026, GNN 27 Oct 2026). Short scheduled 24 Nov 2026 07:00 Sydney.
- 2026-11 — "Thanks to Arsenal": Alastair Cass stormed out as Arsenal lost 3-0 to Brighton, found Sallie stuck chest-deep in mud near Chulmleigh, Devon; two-hour rescue (SWNS 2 Oct 2026, Good News Network 3 Oct 2026). Short scheduled 25 Nov 2026 16:00 Sydney (Metricool best-time slot).
- 2026-11 — "Two Golds": Barshim & Tamberi share Olympic high-jump gold, Tokyo 2020 (CBC, ESPN/AP, World Athletics, Sky Sports, NBC Olympics). Short scheduled 26 Nov 2026 16:00 Sydney.
- 2026-12 — "The Paper Crane": Rika Matsuda, age 7, bike crash in Japan; a stranger in a suit taught her to fold an origami crane, 10 years later she found a hidden message inside, "cherish the moment" (NPR/KUOW 7 Oct 2026, Good News Network 9 Oct 2026). Short scheduled 1 Dec 2026 (Sydney).
- 2026-12 — "Bus Kid and the Bench People": Florida teachers Maren & David Douglass saw a middle-schooler sitting in the dirt at their driveway bus stop, ordered her a bench during David's cancer treatment; thank-you note, "Bus Kid"/"The Bench People" pen pals, little free library, book (Good News Network 31 Oct 2026, Upworthy 16 Nov 2026, via People). Short scheduled 1 Dec 2026 (Sydney).
- 2026-12 — "The Fair Finish": Iván Fernández Anaya let Abel Mutai win after Mutai stopped short of the line, Burlada cross-country, Spain, 2 Dec 2012; coach Martín Fiz's "better person, not a better athlete" (El País, The World/PRI, CNA, MPR News, The Week). Short scheduled 2 Dec 2026 16:00 Sydney (14th anniversary).
- 2026-12 — "The Loud Upstairs Neighbour": Heidi Widmer (Culver City, LA) kept awake by thuds from upstairs, discovered they were her elderly neighbour Carole's walker (Parkinson's, lived alone, broken fridge, no stove); cooked, cleaned, got landlord repairs; ~30M views, GoFundMe >$100K, "Now I got a grandma" (ABC7 LA 19 Aug 2026, Good News Network 19 Nov 2026, Upworthy, Business Insider). Short scheduled 3 Dec 2026 (Sydney).
- 2026-12 — "Grandpa's Tow Truck": Cole Schmidt (Whitehall, MI) found late grandpa Ron Vink's 1968 tow truck on Facebook Marketplace; seller Rob Allor (retired Army vet, St. Ignace) said he had a higher offer, then secretly planned with Cole's wife Destiny and delivered it free, title signed over (WZZM 13 Nov 2026, Washington Post/Inquirer 28 Nov 2026, GNN 1 Dec 2026, Upworthy, Sunny Skyz). Short scheduled 5 Dec 2026 (Sydney).
- 2026-12 — "The Softball Carry": Western Oregon's Sara Tucholsky hit her first career home run, missed first base and her knee gave out; Central Washington's Mallory Holtman and Liz Wallace carried her around the bases (Ellensburg, WA, 26 Apr 2008; AP, Spokesman-Review, CBS News, NCAA.org, TIME). Short scheduled 8 Dec 2026 16:00 Sydney (Metricool best-time slot).
- 2026-12 — "The Piano Grandpa": Frank Grow, 78 (Bowie, MD, Alzheimer's), drove off while daughter Maggie Henkin got coffee; 100+ miles later stranger Angelo Torres found him by a front-lawn piano in Northeast Philadelphia, found Maggie's number in the car and called her (NBC4 Washington 23 Nov 2026, NBC10 Philadelphia 23 Nov 2026, Sunny Skyz 1 Dec 2026). Short scheduled 9 Dec 2026 (Sydney).
- 2026-12 — "The Olympic Fall": Rio 2016 women's 5000 m heat, Nikki Hamblin (NZ) fell and Abbey D'Agostino (USA) tripped over her; Abbey helped her up ("Get up, get up, we have to finish this"), then her knee gave way and Nikki held back for her; Nikki waited at the line to hug her; both got Fair Play awards (CBS/AP, ABC7/ESPN, PBS NewsHour, TIME, World Athletics). Short scheduled 10 Dec 2026 16:00 Sydney (Metricool best-time slot).
- 2026-12 — "The Wedding Strangers": orphaned groom Xu Chenghong, 24 (Yiliang county, Zhaotong, Yunnan), asked strangers online to fill his wedding tables; thousands came (counts disputed 200–30,000), a farmer brought 100 hens ("We are your family."), volunteer chefs, officials moved the feast to the square; bride Luo Chui's thanks; wedding 31 Oct 2026 (Global Times, My Modern Met, Dexerto, SCMP via The Star, The Standard HK, Malay Mail, Mothership). Short scheduled 11 Dec 2026 16:00 Sydney (Metricool best-time slot).
- 2026-12 — "Subway Superman": Wesley Autrey, 50, jumped onto the tracks at 137th St–City College station, NYC, 2 Jan 2007, pushed Cameron Hollopeter (seizure) into the trough and lay on him as the train passed over; "I just saw someone who needed help." (Newsday/Spokesman-Review, ABC News, NYT via Wikipedia/NBC, Carnegie Hero Fund, AP, CBS). Short scheduled 12 Dec 2026 16:00 Sydney (Metricool best-time slot).
- 2026-12 — "The Wave Ring": Jace Harrick proposed to Zoey Mattinson at Calafia State Beach, San Clemente, CA (15 Nov 2026); a wave surged as he lifted her and the 4-carat ring was lost in the surf; searches failed; LA jeweller Kyle Chan ("Oh my god. They lost their ring.") made a free replacement in four days; "People are good." (KTLA & NBC LA 6 Dec 2026, KCAL/KCBS via CNN Newsource 18 Nov 2026, Good News Network 8 Dec 2026). Short scheduled 13 Dec 2026 16:00 Sydney (Metricool best-time slot).
- 2026-12 — "The Brother Carry": Alistair Brownlee half-carried overheating brother Jonny and pushed him over the line ahead of himself, World Triathlon Series Grand Final, Cozumel, Mexico, 18 Sep 2016; Jonny 2nd, Alistair 3rd, Schoeman won, Mola took the title by 4 points; "I wish the flipping idiot had just paced it right" (TIME, SBS/AAP, CNN, Sky Sports, NBC Sports, ITV, Irish Times, CSM, British Triathlon). Short scheduled 14 Dec 2026 (Sydney).
- 2026-12 — "The Train Friend": Than Nhon, taking his grandson to school in Da Nang, Vietnam (2 Dec 2026), dragged motorcyclist Mr Dinh (blacked out after hitting a level-crossing barrier) clear of an oncoming train, then turned him over and realised he was an old friend he hadn't seen in a few years; "I did not know it was Mr Dinh when I pulled him out."; Order of Bravery 6 Dec (AFP via Malay Mail/The Star 6 Dec 2026, VietNamNet 4 Dec, VNA/VietnamPlus 7 Dec, Gulf News, CNN Newsource). Short scheduled 15 Dec 2026 16:00 Sydney (Metricool best-time slot).
- 2026-12 — "The Bolt": Eugenio Monti (Italy) gave Britain's Tony Nash & Robin Dixon a bolt from his own bobsleigh after theirs broke, two-man bob, Innsbruck 1964; Britain gold, Monti bronze; "Go quickly, Mike."; first Pierre de Coubertin fair-play medal, two golds 1968 (Japan Times 2003, Olympics.com, Olympedia, Sports Illustrated 1964, Team GB). Short scheduled 16 Dec 2026 16:00 Sydney (Metricool best-time slot).
- 2026-12 — "The Turkey Bomb": Esther Keim drops frozen Thanksgiving turkeys from a small plane to off-grid Alaska families (since 2022; inspired by a family friend's childhood airdrops and a family for whom "a squirrel for dinner did not split very far between three people"); 42 turkeys in 2026, friend Heidi Hastings flies; Dave Luce, 80: "It makes a great Thanksgiving." (KTUU/Alaska's News Source 24 Nov 2026, AP 28 Nov 2024 via Fortune/NBC4/ADN, ITV, Sunny Skyz). Short scheduled 17 Dec 2026 16:00 Sydney (Metricool best-time slot).
- 2026-12 — "The Turnaround": Larry Lemieux (Canada) left his Finn race in strong wind off Pusan, Seoul 1988 Olympics (24 Sep 1988), pulled Singapore 470 sailor Joseph Chan aboard and stayed by Siew Shaw Her at their capsized boat until help came; finished 11th overall, no medal; "The first rule of sailing is, you see someone in trouble, you help him."; sportsmanship honour from IOC president Samaranch (named Coubertin medal by most outlets; disputed) (CBC Sports, Canadian Olympic Committee, Olympedia, Yahoo Sports CA/Edmonton Journal, Scroll.in, Alberta Sports Hall of Fame). Short scheduled 18 Dec 2026 (Sydney).
- Also used on the channel (avoid repeating): Derek Redmond's dad helping him finish the 1992 Olympic 400 m; Oseola McCarty, the washerwoman who saved $150,000 and gave it to strangers' scholarships.
- (demo only, not published) Jordan Hope gives his shoes to "Mr. Roy", Maricopa AZ.

## Music library
- assets/music_warm_folk.mp3 — ElevenLabs Music v2.5, 155 s, 72 BPM 4/4 (bar 3.33 s). Sections (track time): tender 0–52 s, suspense 53–66 s, lift 66–91 s, folk 92–131 s, resolve 132–149 s. Reuse with bar-aligned crossfades (see story_wrongturn.py). Made on the free plan: replace with a paid-plan track before monetisation.

## Learnings
- 2026-11-25 (production): check period details in audio too — Tokyo 2020 had no spectators, so crowd SFX had to be removed. build_vo.py's loudnorm outputs 192 kHz and mp3 durations run ~1% long vs timing.json; renderers should re-measure onsets.

- 2026-11-25 (YouTube Studio, last 28 days, owner screenshot): Shorts "His leg snapped mid-race…" 1.4k views, "He Lost His Wedding Ring…" (hobbits) 1.2k, "She saved $150,000…" 444, "His GPS Took a Wrong Turn…" 84 (only ~1.5 days old); long-form "The Washerwoman…" 5. Takeaways: iconic moments AND quirky recent news with a strange, visual twist (hobbit costumes) both work; plain local rescue news is weaker, so on even days favour stories with an odd, picture-able twist. Long-form gets ~nothing, so stay Shorts-only. 99.9% of viewers are new, so returning viewers aren't building yet.
- 2026-12-04 (production): shortkit's mix() needs pyloudnorm (pip install). Check vehicle/period SFX (no reverse beeps on a 1968 truck) and show how a vehicle actually arrived (trailer vs driven) per sources; reviewer caught broken rig arms when hands come near the body — use a joined arm() helper.
- 2026-12-07 (production): rig arm reach (~26u) is shorter than the torso (~28u), so hands reach knees/ground only if the body leans; draw legs after the body in sitting poses; space figures ≥31u apart. Reviewer caught a foreground set piece (dugout) drawn over the speaking characters; keep set props behind characters in z-order. Raw VO for 12 lines ran ~48 s; VO_TRIM=1 VO_TEMPO=1.07 got it to 43.6 s naturally.
- 2026-12-08 (production): the idea brief claimed Maggie "heard piano on the call"; no source said so and the researcher caught it. Re-check every brief detail against the sources before writing. Metricool YTVP metrics were still null on 2026-12-08 (only the hobbit Short listed), so no new performance learning.
- 2026-12-09 (production): reviewer flagged the key kindness beat (Nikki holding back) staged as a figure standing facing camera, which read cold; stage every kindness beat with the helper turned toward and leaning/reaching to the other person. Rig: joined hands need ~50u hip spacing; skia drawImage needs skia.SamplingOptions() before a paint. Metricool YTVP metrics still null, so no performance learning.
- 2026-12-10 (production): reviewer caught rig mouth shape 4 (flat-top "D") reading as a grin on a sad line; cap talking mouths to ovals (4→3) for sad/tender expressions. SCMP is paywalled to the fetcher; The Star (AseanPlus) syndicates SCMP's full text for quote checks. Metricool YTVP/YTVV per-video metrics still null, so no performance learning.
- 2026-12-11 (production): reviewer blocked a side-view train-over-figures shot because wheels slid across the figures (read as being run over); keep vehicle parts behind/above characters so they never overlap. Background bystanders kept default smiles during a distress beat; set every face's expression per beat. Metricool daily channel totals peaked 1 Dec (~5.7k) and 2 Dec (~3.0k) but per-video metrics are still null, so no attribution.
- 2026-12-12 (production): in subagents, some fetches (ABC7, KTLA, some GNN pages) timed out on permission prompts; CNN Newsource syndications on Gray TV sites (e.g. azfamily.com) were an easy second source. Reviewer nits: a ring raised by the cheek reads as an earring (keep ringed hands at chest height), and a ring-giving beat with figures standing apart reads cold. Metricool "all videos" (YTVV) rows were empty for 20 Nov–12 Dec, so still no per-video performance data.
- 2026-12-13 (production): reviewer caught (a) caption gaps where _fix_caps() dropped auto chunks without replacing every phrase — build captions as an explicit list and run a caption-coverage check against VO speech runs; (b) a front-facing two-shot "carry" that read as a photo pose — stage support/carry beats side-on and moving, draped arm clearly over the shoulders. skia blur/displacement leave dark frame-edge fringes: use TileMode.kClamp with a crop rect and draw a base pass under displacement layers. Raw VO for 10 lines (~110 words) ran ~48 s; VO_TRIM=1 VO_TEMPO=1.1 gave 44.4 s.
- 2026-12-14 (production): reviewer blocked an invented "memory flash" (two friends waving goodbye with a travel bag) as unreported fact; cut flashbacks or keep them generic. Riders kept default grins on tense lines again; use a flat alert face until the beat turns. New overlap-mask check in story_trainfriend.py tests train-vs-figure clearance automatically. Metricool YTVP06/08 rows still empty, so no performance learning.
- 2026-12-15 (production): reviewer blocked a podium cheer where a raised arm crossed a neighbour's face, a hand on a shoulder that landed on the chin, and figures sliced by the frame edge during push-ins; story_montibolt.py now has a `figcheck` (hand-in-head / head-overlap per frame) — reuse it in multi-figure shots and raise only the outer arm. Kanakuri's 54-year marathon (Stockholm 1912/1967) is a vetted spare odd-day idea. Metricool YTVP06/08 still null, so no performance learning.
- 2026-12-16 (production): reviewer blocked bullseye targets painted under the drops (invented marking) and an engine+music bed as loud as the voice inside the plane; duck engine/music ≥9 dB under in-vehicle lines, and check sacks/props land well clear (≥400 px) of every figure. Composition tip: put figures on the far shore and the action in the foreground so faces sit above the lower-third captions. Metricool YTEV01 rose 8 → 24 over 1–15 Dec, but per-video YTVP06/08 are still empty, so no per-video learning.
- 2026-12-17 (production): reviewer blocked (a) a dark seam at the horizon between sky and sea fills — extend the sky fill under the sea; (b) a medal ceremony staged facing camera with hands on hips and a bare gold ball as "medal" (reads as Olympic gold) — stage hand-overs side-on, leaning in, plain grey disc on a ribbon, then a handshake; (c) a "clinging to the boat" beat with the figure's hand on his forehead — keep both hands on the hull. shortkit fades every caption chunk in from 0, leaving a blank frame between chunks; story_lemieux.py has draw_caption_chain. The music suspense section (53–66 s) is ~8 dB quieter than the rest; lift it ~5 dB. Metricool: the 17 Dec 16:00 Turkey Bomb post FAILED with a YouTube "Video Uploads per day" quota error (Metricool's API project), so check getScheduledPosts for ERROR status each run. YTVP06/08 still empty; YTEV01 24 on 16 Dec.
- Metricool's YouTube per-video metrics (YTVP06/08) came back null on 2026-11-25; use owner screenshots/Studio numbers when available.

- 2026-11-25 (Studio, 28 days): Shorts 4.3k views / +5 subs vs long videos 9 views / 0 subs. 95.2% of views come from the Shorts feed, 3.3% from search. Reach depends on the feed, so the first frame, the hook text and retention matter far more than title or SEO; spend effort on the first 2 s and the loop.

## Automation
- Daily scheduled task "One Small Act daily Short" runs 21:43 Sydney and schedules the Short for 07:00 next morning via Metricool (brand 8307078). Owner does not pre-review; they take down anything wrong themselves.
