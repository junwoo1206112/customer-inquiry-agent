# Portfolio release audit design

## Scope

The project README, evidence handoff, and the existing public GitHub Pages card are the visitor entry points. Historical R3 video and its dated evidence remain immutable. The latest P7 paired run remains the only P7 final run; the preliminary pair is a stability observation, not promotion evidence.

## Copy contract

- Label the video as fixture and the ticket API as a local sandbox.
- Date and separate the old 5/16 result from the newer P7 1/16 on a different synthetic holdout. Never present their difference as a measured trend.
- Show the latest evidence from the public card. Keep direct links to video, Docker, and CI.
- State that `synthetic=true` is a caller assertion and the PII regex blocks recognized forms only. Read endpoints and the ticket sandbox are intended for a trusted loopback host; the sandbox token is not a production authorization system.
- Define comparator `promote=true` as mechanical gate pass and the documented default decision as off.

## Reproducibility

Use a unique run tag to produce two nonexisting P7 output paths and pass those exact paths to the comparator. Do not overwrite historical evidence. Verify Markdown local links, public HTTP links, SHA, local tests and remote OpenSpec strict CI. Current public rendering is a separate check from HTTP 200.

## Closure sequence

F0 begins from draft site PR #1. Publication is a separate approval decision. Record the merged SHA and Pages deployment result before claiming the updated card is public. F1 reads the actual published page at desktop and mobile widths, checks the current card copy and evidence links, and records the observations in a new dated evidence file. Only then close the two pending portfolio audit checkboxes. A draft screenshot or HTTP 200 alone cannot close F1.

F1 found that a GitHub blob URL is an HTML page without video playback in Chromium; the raw WebM URL is downloadable when opened directly but loads as a 57.6s, 1440×900 video source inside an HTML `<video>` element. Publish a static player page with controls, fixture/loopback labeling, links to the project and latest separate model evidence, and a raw-file fallback. Change only the card's video link and script cache version. Verify metadata, actual start-to-end playback, no media error, and mobile layout on the **published** Pages URL. Keep the original R3 WebM and its SHA unchanged.
