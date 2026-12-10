# Library sync: MatGraph in this repo and in other projects

`vendor/matgraph` is a **git submodule**: this repo records an exact commit of the MatGraph library,
not a copy of its files. Everything that renders a PDF here (QA, authoring, Compare mode, the kit)
uses that pinned commit, so the library only changes when you move the pin on purpose.

```
matgraph (library repo, ~/projects/matgraph)   <- pull requests from both projects
      ^                         ^
      | pinned commit          | pinned commit
  mathpdf (this repo)     the other author's exercise generator
```

The library's own docs: `vendor/matgraph/README.md` (use), `CONTRIBUTING.md` (change),
`docs/SYNC.md` (the same sync steps from the library's point of view), `CHANGELOG.md` (history).

## Setup on a machine

```bash
git clone --recurse-submodules <this-repo-url>     # new clone
git submodule update --init                         # existing clone (`./init.sh` does it too)
```

`make check` and `make qa` stop with "MatGraph library missing" if the submodule was never fetched.
Which version you have: `cat vendor/matgraph/VERSION` and `git submodule status`.

## 1. Take a newer library version in (most common)

```bash
git submodule update --remote vendor/matgraph        # fetch the library's main
sed -n 1,30p vendor/matgraph/CHANGELOG.md             # what changed; which bump?
make check && make qa                                 # both tiers on the new version
git add vendor/matgraph
git commit -m "Bump matgraph to $(cat vendor/matgraph/VERSION)"
```

| Bump | What it means for this repo |
|---|---|
| PATCH / MINOR | Safe. Gates must pass; nothing existing renders differently. |
| **MAJOR** | A command or the look changed. Before committing the pin: read the changelog, re-render one or two accepted documents (`build/<stem>.tex` through `scripts/qa_report.py`) and look at them, and expect `golden_documents/` (lite golden snapshot) to need re-checking. Staying on the old pin is always allowed. |

To pin an exact release: `git -C vendor/matgraph fetch --tags && git -C vendor/matgraph checkout v1.0.0`,
then `git add vendor/matgraph` and commit.

## 2. Change the library from here (a new diagram, a class fix)

This is Develop work (one hat per session), done **inside the submodule**, then pushed back:

```bash
cd vendor/matgraph
git switch -c add-<what>                  # never work on a detached HEAD
# edit, following CONTRIBUTING.md (implementation, registry entry, sample, golden, VERSION, CHANGELOG)
make check                                 # the library's gate (or `make library-check` from here)
git commit -am "<message>" && git push origin add-<what>   # open the pull request
```

After the pull request is merged (the other project's owner reviews it) and tagged, take it in as in
section 1, then close any diagram request it answers (`docs/diagram-library.md`). **Never commit this
repo with the submodule pointing at a commit that exists only on your machine**: other clones could
not fetch it. Push the library branch first.

## 3. When the other project changed the library

Nothing happens here until you choose. When you want it: section 1. If it is a MAJOR bump and you are
busy, stay pinned; the two projects may run different versions.

## 4. Conflicts and disagreements

- The registry (`registry.json`) is the contract; a change that breaks an existing signature is a
  MAJOR bump decided in review, not silently.
- Two pull requests touching the same component: the second one rebases on `main` and re-runs
  `make check`; golden PNGs are regenerated, never merged by hand.
- Golden images depend on fonts and rasterizer versions. A golden mismatch that only appears on one
  machine is environmental until proven otherwise: look at the render before regenerating.

## 5. Where the library lives

Today it is a local repository (`~/projects/matgraph`, tag `v1.0.0`) and `.gitmodules` points at that
path. To share it with the other project, publish it (for example a GitHub repository), then in every
consumer:

```bash
git submodule set-url vendor/matgraph <remote-url>
git submodule sync && git submodule update --init
git add .gitmodules && git commit -m "Point matgraph submodule at the shared remote"
```

Merge rights: both owners; every change needs the other side's review (`CONTRIBUTING.md`).

## 6. For someone who only uses the diagrams

`make kit` builds `vendor/matgraph/dist/matgraph-kit-<version>.zip`: a read-only, self-contained copy
with a generated reference. It does not sync back and does not update itself; the version is in its
`VERSION` file. People who will change the library should use the submodule/clone instead.
