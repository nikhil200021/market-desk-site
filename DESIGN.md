---
name: The Market Desk by Nick
description: Daily Dubai and Abu Dhabi market editions drawn as stops on a metro line, with launches as the line under construction.
colors:
  dubai-red: "#E0312B"
  dubai-red-ink: "#B4211C"
  abu-dhabi-green: "#1FA35A"
  abu-dhabi-green-ink: "#157A42"
  launch-blue: "#1E6FD9"
  launch-blue-ink: "#1657AD"
  concourse-steel: "#F3F4F1"
  panel-white: "#FFFFFF"
  sign-black: "#14171A"
  sign-black-raised: "#23282D"
  sign-rule: "#343A40"
  ink-secondary: "#3E444A"
  ink-tertiary: "#61676E"
  rule: "#D5D8D2"
  rule-soft: "#E4E6E1"
  chart-gold: "#C9A04A"
  chart-sand: "#BE9545"
  chart-teal: "#4F9584"
  chart-green-teal: "#5FA37A"
  chart-grey: "#9A938A"
  chart-copper: "#BA6B3C"
typography:
  display:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "clamp(2.7rem, 6.2vw, 5.6rem)"
    fontWeight: 700
    lineHeight: 0.92
    letterSpacing: "-0.012em"
  headline:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "clamp(2.2rem, 4.4vw, 3.8rem)"
    fontWeight: 700
    lineHeight: 0.95
    letterSpacing: "-0.005em"
  title:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "clamp(1.6rem, 2.2vw, 2rem)"
    fontWeight: 700
    lineHeight: 1
  numeral:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "clamp(30px, 3vw, 40px)"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "0.01em"
    fontFeature: "tnum"
  body:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.55
    fontFeature: "lnum"
  reading:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "clamp(18px, 1.45vw, 20px)"
    fontWeight: 400
    lineHeight: 1.62
  label:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "15px"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.08em"
  signage:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "0.06em"
  city-arabic:
    fontFamily: "Noto Kufi Arabic (Kufi Cities subset), Geeza Pro, sans-serif"
    fontSize: "15px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0em"
rounded:
  chip: "3px"
  control: "4px"
  panel: "6px"
  line: "4px"
  stop: "50%"
spacing:
  gutter: "clamp(16px, 4vw, 48px)"
  container: "1320px"
  field-gap: "14px"
  panel-pad: "22px"
  column-gap: "clamp(28px, 4vw, 64px)"
  platform: "clamp(48px, 7vw, 96px)"
components:
  button-primary:
    backgroundColor: "{colors.sign-black}"
    textColor: "{colors.panel-white}"
    typography: "{typography.signage}"
    rounded: "{rounded.control}"
    padding: "0 22px"
    height: "48px"
  button-primary-hover:
    backgroundColor: "{colors.dubai-red-ink}"
  button-light:
    backgroundColor: "{colors.panel-white}"
    textColor: "{colors.sign-black}"
    rounded: "{rounded.control}"
    padding: "0 22px"
    height: "48px"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.sign-black}"
    rounded: "{rounded.control}"
    padding: "0 22px"
    height: "48px"
  button-ghost-hover:
    backgroundColor: "{colors.sign-black}"
    textColor: "{colors.panel-white}"
  input-field:
    backgroundColor: "{colors.panel-white}"
    textColor: "{colors.sign-black}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "48px"
  nav-link:
    backgroundColor: "transparent"
    textColor: "{colors.rule-soft}"
    typography: "{typography.signage}"
    rounded: "{rounded.control}"
    padding: "10px 12px"
  nav-link-current:
    backgroundColor: "{colors.panel-white}"
    textColor: "{colors.sign-black}"
  chip:
    backgroundColor: "{colors.rule-soft}"
    textColor: "{colors.ink-secondary}"
    rounded: "{rounded.chip}"
    padding: "0 10px"
    height: "28px"
  chip-status-now:
    backgroundColor: "{colors.launch-blue}"
    textColor: "{colors.panel-white}"
    rounded: "{rounded.chip}"
    padding: "0 10px"
    height: "28px"
  departure-board:
    backgroundColor: "{colors.sign-black}"
    textColor: "{colors.panel-white}"
    rounded: "{rounded.panel}"
    padding: "14px 20px"
  ticket:
    backgroundColor: "{colors.panel-white}"
    textColor: "{colors.sign-black}"
    rounded: "{rounded.panel}"
    padding: "20px 22px 22px"
  station-code:
    backgroundColor: "{colors.dubai-red-ink}"
    textColor: "{colors.panel-white}"
    rounded: "{rounded.panel}"
    size: "clamp(76px, 8vw, 104px)"
---

# Design System: The Market Desk by Nick

## Overview

**Creative North Star: "The Market Is a Metro Line"**

The whole site is a bright station concourse in the Dubai Metro and RTA wayfinding tradition. Every dated edition is a stop on its city's line; every upcoming launch is a station on the line still being built. Navigation is literal: a thick coloured line strip runs under the masthead, its round stop markers are links, and edition pages carry previous stop and next stop controls along the same line. A small black train runs once along the strip to today's stop on load, and stays docked there.

The ground is pale steel, the signs are near-black panels carrying white condensed capitals, and colour is reserved for the lines themselves. Density is that of transit signage: big condensed headlines set tight, numbers on black departure boards in tabular figures, and short plain text under them. The site reads like a private research desk that happens to be laid out as a transit map, never as a property portal. It rejects the category's skyline photo with gold luxury trim and the generic blog grid of posts.

Material is flat paint and printed panels: no glass, no smooth colour gradients, no stock skylines. Depth comes from the contrast of black sign panels on a light ground, with one soft lifted shadow reserved for the panels that hold numbers and the form.

**Key Characteristics:**
- Three line colours with one meaning each: Dubai red, Abu Dhabi green, launches blue (the line under construction).
- Thick round-capped line strips with round stop markers; a solid line for published editions, a dashed open end for what is not built yet.
- Near-black sign panels with white Barlow Condensed capitals for the masthead, boards, ticket head, footer and dark sections.
- Bilingual city names: Arabic in Noto Kufi, set only for "Dubai" and "Abu Dhabi".
- Tabular figures for every number that is compared.
- Phone first: line strips scroll horizontally, the launch line turns vertical, the form sits within the first two screens.

## Colors

A neutral steel-and-black concourse where saturated colour appears only as a line, and each line means one thing.

### Primary
- **Dubai Line Red** (dubai-red): the Dubai line strip, its stop rings, the city section rule, the open caret in the form. The default line on any page that is not about Abu Dhabi or launches.
- **Dubai Red Ink** (dubai-red-ink): the darker red used wherever white text sits on red (the station code tile on Dubai pages, primary button hover), plus form error text. Never set white text on the brighter line red.

### Secondary
- **Abu Dhabi Line Green** (abu-dhabi-green): the Abu Dhabi line strip and stop rings.
- **Abu Dhabi Green Ink** (abu-dhabi-green-ink): white-text surfaces and hover states on Abu Dhabi pages.

### Tertiary
- **Construction Blue** (launch-blue): the launches line, the line under construction. Also the focus outline colour across the site, and the "now launching" status chip.
- **Construction Blue Ink** (launch-blue-ink): white-text surfaces and link hover on launch pages.

### Neutral
- **Concourse Steel** (concourse-steel): page ground everywhere.
- **Panel White** (panel-white): cards, the form ticket, line bars, figures, next and previous stop controls.
- **Sign Black** (sign-black): sign panels (masthead, departure board, ticket head, dark platforms, footer), primary buttons, and the main text ink.
- **Raised Sign** (sign-black-raised): hover and the narrow-screen nav row inside sign panels.
- **Sign Rule** (sign-rule): row dividers inside black panels.
- **Secondary Ink** (ink-secondary) and **Tertiary Ink** (ink-tertiary): supporting text, labels and captions on light grounds. Tertiary Ink is the lightest text allowed on steel or white.
- **Rule** (rule) and **Soft Rule** (rule-soft): section borders, list dividers, card outlines; Soft Rule also fills neutral chips.

### Chart Inks (data palette)
- **Gold** (chart-gold), **Sand** (chart-sand), **Teal** (chart-teal), **Green-Teal** (chart-green-teal), **Grey** (chart-grey), **Copper** (chart-copper): the editions' original chart colours, darkened to read on a light ground. Used only inside charts, chart legends and the KPI swatches on departure boards. They are kept as a separate palette because the edition captions name these colours ("the teal bar", "the gold line"); changing the hues would make the copy wrong.

### Named Rules
**The One Line, One Meaning Rule.** Red is Dubai, green is Abu Dhabi, blue is launches. A line colour never decorates anything that is not on that line, and the chart inks never stand in for a line.

**The Ink Variant Rule.** White text never sits on a bright line colour. Any filled surface carrying white text uses the line's -ink variant.

**The Captions Name the Colours Rule.** Chart inks change only together with the captions that name them.

## Typography

**Display Font:** Barlow Condensed (with Arial Narrow, sans-serif), weights 500, 600, 700
**Body Font:** Barlow (with system-ui, sans-serif), weights 400, 500, 600
**City Names:** Noto Kufi Arabic 600, subset to the glyphs of the two city names (with Geeza Pro)

**Character:** Transit signage over a quiet grotesque. Barlow Condensed carries every sign, number and label in capitals or tight display caps; Barlow carries the reading at a comfortable size.

### Hierarchy
- **Display** (700, clamp(2.7rem, 6.2vw, 5.6rem), 0.92): the current stop's headline on home and edition pages. Page heads on index pages run slightly larger (clamp(3rem, 7vw, 6rem), 0.9); launch heroes clamp(2.6rem, 5.4vw, 4.8rem).
- **Headline** (700, clamp(2.2rem, 4.4vw, 3.8rem), 0.95): platform (section) headings, always led by a short line-colour bar.
- **Title** (700, clamp(1.6rem, 2.2vw, 2rem), 1): launch station names, figure titles, ticket head (28px, capitals).
- **Numeral** (700, clamp(30px, 3vw, 40px), tabular): KPI values on the departure board; 28px on the mini board, up to 38px on fact rows. Units follow in a smaller 600 weight.
- **Body** (400, 17px, 1.55, lining figures): default text. The take paragraph runs 17 to 19px at 1.6, max 62ch.
- **Reading** (400, clamp(18px, 1.45vw, 20px), 1.62, max 64ch): edition body copy.
- **Label** (600, 15px, 0.08em, uppercase): field labels, board row heads, spec keys, chips (14px, 0.07em).
- **Signage** (700, 17 to 18px, 0.06em, uppercase): nav links, buttons, "more" links, stop dates.

### Named Rules
**The Signs Are Condensed Rule.** Anything that names, labels, counts or directs is Barlow Condensed; anything that explains is Barlow. Never set paragraphs in the condensed face.

**The Tabular Numbers Rule.** Every compared figure (KPIs, facts, chart values) uses tabular figures.

**The Two Words of Arabic Rule.** The Arabic face is loaded for the two city names only and appears beside the English name, never alone and never for other copy.

## Layout

Content sits in a centred container (1320px max) with a fluid gutter (clamp(16px, 4vw, 48px)). Pages stack full-width bands: the black masthead, a white line bar holding the line strip, then "platforms", sections separated by a 1px rule with generous vertical padding (clamp(48px, 7vw, 96px)); some platforms invert to black.

The home and edition pages use a two-column concourse: main content on the left, the report ticket (320 to 420px) on the right, sticky on desktop. Launches run on a horizontal line of stations (minimum 176px each) that scrolls sideways when it overflows. The editions index shows each city as a vertical line with dates on stops, grouped by month.

Breakpoints: at 1080px the two-column grids collapse and the ticket drops under the content (max 560px). At 820px the masthead nav moves into a horizontally scrolling nav row, the line strip uses fixed 100px stops and scrolls with snap, departure-board rows restack into two-line cards, and the launches line turns vertical with the line on the left and a thumbnail on the right. At 420px the WhatsApp button collapses to its icon.

## Elevation & Depth

Mostly flat. Depth is the contrast of black sign panels against the steel ground, plus thin rules. One soft lifted shadow exists, and it marks panels that carry the proof or the ask: the departure board, the ticket form, and launch cards on hover.

### Shadow Vocabulary
- **Lifted panel** (`box-shadow: 0 1px 2px rgba(20,23,26,.06), 0 12px 32px -12px rgba(20,23,26,.18)`): departure board, ticket, station card hover.
- **Station ring** (`box-shadow: 0 0 0 5px #fff, 0 0 0 8px #14171A`): the current stop on a line, ringed in white then black. On the editions map the inner ring uses the ground colour.
- **Train** (`box-shadow: 0 2px 6px rgba(0,0,0,.25)`): the train marker only.

### Named Rules
**The Proof and the Ask Rule.** Only the panels that hold numbers or the form lift off the ground. Everything else stays flat.

## Shapes

Small, practical corners: 3px chips, 4px controls (buttons, inputs, tabs, nav links), 6px panels and cards. Lines are 8px strips (12px for section bars) with fully rounded ends; stops are circles with a thick ring in the line colour (24px with a 5px ring on the strip, 30px with 6px on vertical lines, 34px with 7px on the launches line). The current stop fills with the line colour. A line that is not built yet ends in a dashed segment; a stop that is only expected (the "what to watch" list) is drawn with a dashed ring on a dotted line. The station code tile is a square with a 6px corner carrying the day and month.

## Components

### Buttons
Signage you can press: condensed capitals, firm and plain.
- **Shape:** gently squared (4px), 48px tall, 22px side padding, 18px Barlow Condensed 700 at 0.06em.
- **Primary:** sign black with white text; hover fills with the current line's ink colour; active nudges down 1px.
- **Light:** white with sign-black text, for use on black platforms.
- **Ghost:** transparent with a 2px inset sign-black outline; hover inverts to black.
- **Icons:** inline 18px SVG (WhatsApp, download, arrow) before or after the label.

### Chips
- **Style:** 28px tall, 3px corners, Soft Rule fill, 14px condensed capitals in Secondary Ink.
- **State:** status chips are sign black; "now launching" status uses Construction Blue.

### Cards / Containers
- **Corner Style:** 6px.
- **Background:** Panel White on the steel ground; 1px Rule border on figures, mini boards and stop controls.
- **Shadow Strategy:** flat, lifted only per the Proof and the Ask Rule.
- **Internal Padding:** 18 to 28px.

### Inputs / Fields
- **Style:** 48px tall, white, 1.5px grey border (#B9BEB7), 4px corners, 17px Barlow 500, caret in the line colour; uppercase condensed label above.
- **Hover / Focus:** border darkens on hover; focus switches the border to sign black with a 3px Construction Blue halo at 25%.
- **Error:** invalid fields take a Dubai Red Ink border; the form error is a soft red panel with red-ink text.

### Navigation
- **Masthead:** a black station sign band (68px; 58px on phones) with "THE MARKET DESK" in white condensed capitals and "by Nick" in grey. Nav links are condensed capitals with a coloured pip naming their line (a split red and green pip for Editions); hover raises to Raised Sign; the current page inverts to a white tab. The WhatsApp button sits at the end.
- **Phone:** links move into a scrolling nav row on Raised Sign below the masthead.
- **Global focus:** 3px Construction Blue outline, 3px offset.

### Line Strip (signature)
The navigation. A white bar under the masthead holds the line's name (with a short line swatch and the Arabic city name) and a horizontal run of the last seven stops on an 8px line. Each stop is a link with its date in condensed capitals and a two-line title. The current stop is filled and ringed, its date set white on a black tab. On load the strip scrolls the current stop into view and the train runs to it once (1.6s, ease-out expo), skipped under reduced motion.

### Departure Board (signature)
A black panel with a grey condensed header row ("The numbers", date and city) and a table of three or four KPIs: label with a chart-ink swatch, the value in large tabular condensed figures with its unit, and a short note. On phones each row restacks into a two-line card.

### Ticket (signature)
The report form as a ticket: a black head with the title in condensed capitals and a white "PDF" tab with a folded corner in the line colour, then name, phone (country code plus number), email, consent and a full-width primary button. On success it swaps to a confirmation with download and WhatsApp buttons.

### Station Code
A square tile in the line's ink colour holding the day number and month in white condensed capitals, set beside the current stop's headline.

## Do's and Don'ts

### Do:
- **Do** give every edition, launch and section exactly one line colour, set through the city class, and use its -ink variant for any white text on colour.
- **Do** draw lines as 8px rounded strips with circular stop rings, and end unbuilt lines in a dashed segment.
- **Do** set signs, labels, dates and numbers in Barlow Condensed capitals, and compared numbers in tabular figures.
- **Do** keep sign panels near-black (#14171A) with white or light grey text, and the page ground pale steel (#F3F4F1).
- **Do** keep chart inks to the six-colour data palette, inside charts and KPI swatches only.
- **Do** keep motion to the single train run and small hover moves (stop dots scale, cards lift 3px, images zoom 4%), all removed under reduced motion.
- **Do** keep copy plain and dated, with no em dashes and none of the words buy, buyer, purchase, money, cash or cheapest.

### Don't:
- **Don't** use a line colour for decoration, or use one city's colour on another city's content.
- **Don't** set white text on the bright line colours (#E0312B, #1FA35A, #1E6FD9).
- **Don't** use smooth colour gradients, glass or blur effects, or stock skyline photography. Gradient syntax is fine only for the hard-edged dashed line ends and the split pip.
- **Don't** set body copy in the condensed face, or use the Arabic face for anything except the two city names.
- **Don't** add shadows to surfaces that hold neither numbers nor the form.
- **Don't** recolour chart inks without updating the captions that name them.
