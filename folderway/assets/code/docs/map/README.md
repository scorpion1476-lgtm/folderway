# Map of the code

For anyone about to change something: what is this, and what else moves with it.

| File or folder | Holds |
|---|---|
| `things/` | One card for each main thing, such as customer, order or price |
| `actions/` | One card for each thing that happens, such as sign-in or payment |
| `effects.md` | What to look at when something changes, with links to the cards |

- Start with the few things that change often. A card says why something is built this way, and does not repeat the code.
- Every statement names its file, such as `src/orders.py`. A card that no longer matches the code is corrected in the same change.
- `_index.md` is built by `python tools/check.py --index`. Do not edit it by hand.
