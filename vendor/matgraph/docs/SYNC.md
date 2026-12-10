# Keeping projects in sync with the library

The library is one git repository. Each consuming project holds it as a **git submodule pinned to
an exact commit**, so a project only changes when its owner deliberately moves the pin.

```
matgraph (this repo)  <--- pull requests from either project
     ^        ^
     |        |  submodule, pinned commit
 mathpdf   exercise-generator project
```

## Taking in a new version (consumer)

```bash
git submodule update --remote vendor/matgraph     # fetch the library's latest main
cat vendor/matgraph/CHANGELOG.md | head -30         # read what changed and the version bump
# run your project's own checks and re-render the documents that use the library
git add vendor/matgraph && git commit -m "Bump matgraph to <version>"
```

- **PATCH / MINOR**: safe to take; run your checks.
- **MAJOR**: look at the changelog first. Re-render the documents that matter and compare them by eye
  before committing the new pin. Until then you can stay on the old pin indefinitely.

To pin an exact release instead of `main`: `git -C vendor/matgraph checkout v1.2.0` then commit.

## Sending a change back (either project)

Work inside the submodule as in any clone:

```bash
cd vendor/matgraph
git switch -c add-triangle-component
# edit, then:
make check
git commit -am "Add triangle component" && git push origin add-triangle-component
# open a pull request on the library; after merge the other side takes it in as above
```

Then bump the pin in your own project once the pull request is merged. Never leave local,
unpushed commits in `vendor/matgraph`: other clones of your project could not fetch them.

## First time in a project that already uses it

```bash
git clone --recurse-submodules <project-url>
# or in an existing clone:
git submodule update --init
```

## Without git (view-only consumers)

`make kit` builds `dist/matgraph-kit-<version>.zip`: class, diagrams, fonts, reference
(`DIAGRAMS.md`), agent guide, starter and examples. It is read-only: changes made inside it cannot
come back, and it does not update itself. The `VERSION` file inside tells which version it is.

## Where the library lives

During setup the library is a local repository (`~/projects/matgraph`). Once it has a remote
(for example on GitHub), point every submodule at it:

```bash
git submodule set-url vendor/matgraph <remote-url>
git submodule sync && git submodule update --init
```

Merge rights and the review rule are in `CONTRIBUTING.md`.
