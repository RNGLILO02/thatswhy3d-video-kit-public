# Reference photographs are not included

This directory is where `examples/treatment-motion/prepare.py` and `examples/cinematic-stills` look for optional reference photographs. None of those photographs are in this repository. Do not add clinical records, radiographs, or scan results.

## Supplying a photograph

Every photograph you drop here needs a sidecar file next to it named `<stem>.credit.json` (for `forceps.jpg`: `forceps.credit.json`), copied from the photo's source page:

```json
{
  "creator": "Name as given on the source page",
  "source_url": "https://commons.wikimedia.org/wiki/File:...",
  "license": "CC BY-SA 4.0",
  "license_url": "https://creativecommons.org/licenses/by-sa/4.0/"
}
```

`creator`, `source_url` and `license` are required. The treatment-motion and cinematic builds take the on-screen and `C_credits.txt` credits from this file only and stop with a message if it is missing or incomplete. They never derive a license from the file name or from the table below. Placeholders carry no photo credit. Photos and sidecars in this folder are git-ignored. Share-alike obligations stay with any adapted CC BY-SA image.

## Expected files

The original production used public-domain and Creative Commons photographs for equipment identification only, then left the files out of the public kit. The table lists the file names the builds look for and what each inset shows. The license column records what the original production's photo was under. It is **not** a grant for whatever file you supply: use your photo's own sidecar.

| Local file | Subject | License of the original production's photo | Shots |
|---|---|---|---|
| `dental-chair.jpg` | Empty dental chair | Public domain | C01, D01 |
| `intraoral-scanner.jpg` | Intraoral scanner in a cradle | CC BY 4.0 | D02 |
| `elevators.jpg` | Dental elevators | CC BY-SA 4.0 | C05, D06 |
| `forceps.jpg` | Extraction forceps | CC BY-SA 3.0 | C05, D06 |
| `sutures.jpg` | Suture needle | Public domain | C06, D07 |
| `explorer.jpg` | Dental explorer | CC BY-SA 3.0 | C08, D09 |
| `high-speed-handpiece.jpg` | High-speed handpiece | CC BY 4.0 | C10, D11 |
| `burs.jpg` | Diamond burs | CC BY-SA 3.0 | D11 |
| `composite-syringes.jpg` | Composite dispensers | Public domain | D14 |
| `led-curing-light.png` | LED curing light | CC BY-SA 3.0 | C13, D14 |
| `articulating-paper.jpg` | Tray with articulating paper | CC BY-SA 4.0 | C14, D16 |

The treatment-motion inset for articulating paper uses the generated still in `assets/flow/reference/`, not the photograph above. Missing files become flat placeholder plates. The build says so in the credits.
