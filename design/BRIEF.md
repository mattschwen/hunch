# Hunch: drawing the tones

A brief for a type designer.

## What Hunch is

Hunch is a monospaced variable font with a small neural network in its tables. As someone types,
the network reads the tone of the line (glad, calm, angry, sad, scared, urgent, sarcastic) as seven
numbers from 0 to 1, and each number drives one axis of the font. The reading is done; it is tested
against people and against other models. What a letter looks like at the far end of each axis is
not, yet: since 5.58 each tone draws the letters' skeletons with a pen and proportions of its own,
worked out in code (src/pens.py): joy a round heavy pen, calm a broad nib at an angle, anger a square black
pen with spiked ends, sadness a dragging hairline, fear a thin shaking pen, urgency a condensed italic,
sarcasm a pointed pen with ball ends. Each is a typeface of its own at full strength, but made by rule,
not drawn. That is the part we would like a designer to draw.

Try it: https://hunch-ebon.vercel.app (type at the top of the page: the field takes the tone of your line, and further down the same line is drawn in each of the seven).

## What we are asking for

For each tone, the lowercase alphabet (and, if you like, the capitals, digits and marks) drawn as
that tone would look at its strongest. Start with one tone. Sarcasm is the one that has never had a
shape of its own: what does a sarcastic `o` look like, or a sarcastic `p` or `v`?

| Tone | File | The feeling, at its strongest | A line that reads strongly this way |
| --- | --- | --- | --- |
| joy | `joy.ufo` | glad, delighted, warm | I am so happy to see you |
| calm | `calm.ufo` | at ease, unhurried, reassuring | Sitting by the fire with tea, no plans at all |
| anger | `anger.ufo` | furious, fed up, hostile | I am absolutely furious about the bill |
| sad | `sad.ufo` | grieving, lonely, let down | It is the first winter without her |
| fear | `fear.ufo` | scared, anxious, uneasy | I think someone followed me home |
| urgent | `urgent.ufo` | in a hurry, time-critical | The flight is boarding now, run! |
| sarcasm | `sarcasm.ufo` | says the opposite of what it means | Oh great, another meeting |

Tones mix. "Lovely, the parcel was left in the rain again" reads as sarcasm and anger together, and
the letter shown is the default plus both changes, each scaled by how strong it is. So draw each tone
on its own, as a change from the default letter, and expect it to be combined with others.

## How to draw

1. Open `design/masters/default.ufo` (Glyphs, FontLab, RoboFont and others open UFO). It holds the
   94 letters, digits and marks the tones move, exactly as the font draws them at rest: 1000 units
   to the em, every letter 600 units wide.
2. Save a copy as `design/masters/<tone>.ufo`, for example `sarcasm.ufo`.
3. Move points. Do not add or remove points or contours, and do not change their order or the start
   point of a contour: the font blends between the two drawings point by point, so they must match.
   Keep the curves quadratic (TrueType), as they are in the file. A letter that does not match is
   left out of the build (it says which) and keeps the face worked out in code; the others are used.
4. Keep each letter inside its 600-unit width. Width does not change with tone; the lines must break
   in the same places whatever they feel.
5. You need not draw every letter. Any letter you leave out keeps the face worked out in code.

`design/reference/<tone>.ufo` shows the faces worked out in code, point for point as the font has them.
They are there to see what exists, not to follow.

## What happens on top of the drawing

The font also moves letters while a tone is up: joy rides a slow wave, calm breathes, anger shakes,
sadness sinks, fear twitches, urgency lunges forward. That motion is separate and stays; your drawing
is the shape the letter takes, the motion is where it sits. The blend starts at an eighth of the
tone's strength and reaches your drawing at full strength.

## How to see it

Put the file in `design/masters/`, then run `python src/build.py`. The build says how many letters it
took from each file. Open `specimen.html` and type; or ask us, and we will build it and send a link.

## The numbers that matter

- Units per em 1000, advance 600 for every letter, x-height 520, cap height 700, stem 84 units.
- 94 glyphs per tone; the lowercase alphabet alone is 26.
- Seven tones; one is enough to start.
