# Examples

## Request

"Make a social card for the v3.28 release notes."

## Do

`images.py make card -o card.png --set title="Release notes, v3.28" --set eyebrow=Changelog`, open the PNG, report path, size, and that the look was checked.

## Request

"Draw a detailed portrait."

## Do

`images.py plan custom --code-bytes 26000`. Exit 3: say "about 21,000 tokens in code against a few hundred for a model; want a model, or code anyway?" Build only after the answer.
