# Map of the code

For anyone about to change something: what is this, and what else moves with it.

| File or folder | Holds |
|---|---|
| `things/` | One card for each main thing, such as customer, order or price, with a list of its files and what each does |
| `actions/` | One card for each thing that happens, such as sign-in or payment |
| `effects.md` | What to look at when something changes, with links to the cards |

- Start with the few things that change often. A card says why something is built this way, and does not repeat the code.
- Every statement names its file, such as `src/orders.py`. A card that no longer matches the code is corrected in the same change.
- `covers:` at the top of a card names its folders or files. `python tools/check.py --index` builds the list of files from it, and the check names code that is on no card. A folder below another card's folder may have a card of its own.
- The first line of a code file says what the file does. The list takes it from there.
- A card says when something is only planned, or is an old way that still runs, so that nobody builds on it.
- What points here from outside, such as a scheduled job or another project, cannot be seen from inside. Ask the owner, and write it on the card.
- `_index.md` is built by `python tools/check.py --index`. Do not edit it by hand.
