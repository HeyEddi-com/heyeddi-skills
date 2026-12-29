# Pieces: what each kind needs

Sizes come from `brand.py channels`. Platforms change them: check the platform's own page before an export. Everything here is a draft file for a person to post. This skill never posts.

## Poster

- **Job:** stop a person, deliver one message, point to one next step.
- **Content:** a headline (3 to 8 words), one image or graphic, the facts (when, where), the brand, one action.
- **Layout:** pick a layout from `craft-layout.md` (big type, image and title, Swiss grid). Headline at the golden or thirds line. Facts quiet at the bottom.
- **Size:** A3 or A2 at 300 dpi with 3 mm bleed for print. Screen posters use the channel size.
- **Check:** readable from the intended distance (25 mm letter height per 3 m), text 5 mm inside the trim, CMYK noted.

## Social image

- **Job:** one idea per image. The first line must work as a thumbnail.
- **Feed post:** 4:5 (1080 by 1350) uses the most space. Square works anywhere.
- **Story or reel cover:** 9:16 (1080 by 1920). Keep text inside the safe box from `brand.py grid --channel instagram-story`.
- **Profile grid:** a post may be cropped in the profile view. Keep the main message in the middle.
- **Text:** at least 2.2 percent of the short side. Under 12 words if possible.
- **Alt text and caption:** write alt text for every image. The caption is copy: draft it with `heyeddi-gtm-content`, not here.

## Carousel

- Slide 1: the hook, a promise. Slides 2 to N: one point each, same grid, same positions. Last slide: one action.
- Number the slides in small type. Show a swipe cue on slide 1.
- Same layout on every slide. Only the content changes.

## Series template

When a piece repeats (weekly tip, quote, stat), design the template once: a grid, a logo spot, type roles, two colour roles, and a rule for the image. Save it in `.heyeddi/brand/templates/` and note it in `channels.md`.

## Cover and thumbnail

- A thumbnail is seen at about 200 px wide. Test at that size.
- One face or one object, a few words, high contrast. Leave the corner where the platform puts a timestamp clear.

## Web banner and Open Graph card

- Open Graph: 1200 by 630. Text in the middle 80 percent. The brand and a title.
- Hero banner: follow `heyeddi-design` and `heyeddi-site-visibility`. This skill supplies the brand rules and the image.

## Email header

- Design at 1200 px wide, shown at 600. Keep text live in the email body where possible, not baked into the image.

## Favicon and app icon

- See `craft-logo.md` for sizes. Test at 16 px.

## Print collateral (card, flyer, sticker)

- Business card: 85 by 55 mm or 90 by 50 mm, with 3 mm bleed. Text at least 7 pt.
- Flyer: A5 or A6. One message and one action.
- Send the printer a PDF with bleed and a note on colour. Ask for a proof.

## Video

- Titles, colour and type follow the brand files. Production is `heyeddi-video`. The brand check applies to its title cards and captions.

## Presentation

- 16:9. One idea per slide. The same grid on every slide. Type at least 24 pt.
