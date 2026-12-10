# Contributing

Anyone who uses the library may change it, from either project. The rule that keeps both projects
safe: **nothing is merged unless `make check` passes and the version and changelog are updated.**

## Add a new diagram component

A component is only accepted with all of these (this is the contract `tools/check.py` enforces):

1. **Implementation** in `matgraph-diagrams.sty`, built on the existing `mg/*` styles and `mgColor*`
   tokens. No raw colours, hex values or hard-coded stroke widths outside those styles.
2. **Registry entry** in `registry.json`: `id`, `status`, `summary` (what it draws and when to use it),
   `provides` (`environment`, public `commands`; helpers go in `internal`), `signature` (one entry per
   environment and public command: arguments in order and meaning), `param_rules`, `used_by`,
   `reference`, `golden`, `style_deps`.
3. **Reference sample** `samples/diagrams/<name>.tex` using the environment; each case inside a `plot`
   card with a caption. It is also the snippet users copy, so keep the first card small and typical.
4. **Golden render**: run `make goldens`, then **open the changed PNG and look at it**. The script
   blesses whatever renders today.
5. **Version and changelog**: a new component is a MINOR bump (`VERSION`, `CHANGELOG.md`).

Then `make check`. The kit documentation is generated from the registry, so it needs no hand edit.

## Change an existing component or the class

| Change | Version | Extra duty |
|---|---|---|
| Fix with no visible change | PATCH | Goldens must stay identical. |
| New optional argument or command, existing documents unchanged | MINOR | Update signature + sample + golden if the sample changes. |
| Anything that changes an existing command's arguments or how existing documents look | **MAJOR** | List the effect in the changelog; consumers re-check their documents (see `docs/SYNC.md`). |

A visible look change (colours, boxes, fonts) is MAJOR even when no command changes, because
finished PDFs of the consumers will render differently.

## Rules of the house style

- Minimal diagrams: shape plus marked points; numbers go in the caption and on axis ticks.
- The library draws what it is told. It does not check that marked values are mathematically true;
  the author does, and the consumer's own QA does.
- Polish text in samples; no em dashes.

## How to submit

1. Branch from `main`, make the change, run `make check`.
2. Open a pull request. State: what changed, the version bump and why, and for any golden change
   attach the new PNG.
3. The other project's owner reviews it (merge rights: both owners). Review checks the contract
   above and that the bump level is honest.
4. After merge, tag the commit `v<VERSION>` so consumers can pin it.

## Requests without code

If you only need a diagram that does not exist, do not draw it by hand: open an issue (or the
equivalent request in your project) saying what it must show, with a concrete example and suggested
parameters.
