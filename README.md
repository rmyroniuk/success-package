# Success Package Project

## What This Is
A Python tool that generates SAP Success Package PowerPoint decks (.pptx) from a
template file + structured data. One template, many packages — each defined by
swapping out `package_data.py`.

## Files
- `create_package.py` — main build script; reads `package_data.py` and writes output .pptx
- `package_data.py` — all content for the current package (cover, modules, descriptions)
- `builder.py` — lower-level utility for inspecting and applying JSON-driven changes to existing .pptx files
- `template.pptx` — master slide template; never modify this directly

## How to Run
```
python create_package.py <output.pptx>
```
Default output path (if no arg): `C:\Users\rober\Downloads\<package title>.pptx`

## Key Architecture Decisions
- All text manipulation is done via direct lxml XML editing, not python-pptx's
  high-level API. This is intentional — python-pptx's text assignment destroys
  formatting.
- Run templates are captured from the first existing run in each shape, then
  deep-copied to preserve font size, color, and style.
- **endParaRPr must always be the last child of `<a:p>`** or PowerPoint renders
  the paragraph as blank. Every function that rebuilds a paragraph must save,
  strip, and re-append `endParaRPr` last.

## Slide Structure (template)
- Slide 0: Cover
- Slide 1: Summary (package overview + 6 module buttons + descriptions)
- Slides 2–N-2: Module slides (one per module)
- Slide N-1: Closing

## Shape Name Mapping (Summary Slide — slide 1)
Module buttons: `Rectangle: Rounded Corners 3/1/2/8/36/22` → modules 1–6
Module descriptions: `TextBox 4/30/29/15381/19/35` → modules 1–6
Package description body: `TextBox 15365`
Business value bullets: `TextBox 15368`
Summary title: `Title 13`

## Package Data Structure (`package_data.py`)
Each module requires: `number`, `name`, `slide_prefix`, `summary_description`,
`overview`, `topics` (list), `core_capabilities`, `core_capability_bullets` (list),
`services` (list), `services_optional` (list), `time_allocation`, `session_duration`.
Optional: `button_name` (if module name is too long for the button).

## SAP Language Notes
- Use "SAP BTP" not "BTP" alone on first reference
- Service names are always capitalized: "SAP AI Core", "SAP Generative AI Hub"
- Package naming convention: `<Topic> Success Package`
- Slide prefix format: `"SAP BTP Artificial Intelligence – "` (en dash, not hyphen)
