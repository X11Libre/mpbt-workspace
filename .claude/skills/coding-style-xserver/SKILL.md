---
name: coding-style-xserver
description: "Xlibre coding style for the X server source. Applies only to new code — not retroactively to existing code unless a styling cleanup is explicitly requested. Use when writing or reviewing new/modified code in the xserver source tree."
---

# Coding guidelines for xserver source

## When to use

* applies only for new code - don't change existing code
* also for code blocks that are already replaced by some commit for other reaons
* also when explicitly instructed to do a styling cleanup

## Formatting rules

* keep diffs minimal: make only changes required by the task; avoid unrelated cleanup, cosmetic edits, churn, and gratuitous reformatting
* always use braced bodies on `if`/`while`/`for`/`else` (starting brace at same line, eg `if (...) {`)
* use stdbool's `bool` instead of Xlib's `Bool` for new functions, parameters, return values, and fields whenever possible; retain `Bool` only where compatibility, an existing interface, or a required Xlib API dictates it
* `assert()` is forbidden in production/server/driver code. Use it only in test code; production code must validate conditions and handle failures explicitly (return an error, fail safely, or use the established server error path)
* indent with 4 spaces instead of tab
* on `#else` and `#endif` add the original `#if(def)` expression as comment, if the whole block spans more than 50 lines or several nested conditionals

## Function declarations

* keep the return type and function name on the same line; never insert a line break between them, even when the declaration is long
* declare local variables at the point where they are first needed; keep their scope as narrow as practical, and avoid declarations far ahead of their first use
* keep attributes (eg `_X_EXPORT`) on that same line as the return type and function name
* all (non-static) functions should be documented (doxygen-@-style) within the header
* static functions shall be documented at their declaration/implementation
* no `extern` on function prototypes, only needed on variables

## Include order

* 1st block: compile config files (eg. `<dix-config.h>`)
* 2nd block: system includes (libc, xlib, ...)
* 3rd block: xserver includes (with path, eg. `dix/dix_priv.h`
* 4th block: local directory includes
* keep one newline between blocks (and last block and start of actual code)

## exporting

* only symbols supposed to be used by drivers / modules shall be `_X_EXPORT`'ed.
* if symbol is needed by external drivers, shall be declared in public SDK header (./include/*.h)
* if it's needed only by internal modules or drivers (eg. `modesetting` or `glx`), inside a private header (`*_priv.h`), but still X_EXPORT'ed.
* document who really needs it

## Misc

* every new file, including headers and test files, must start with the appropriate `SPDX-License-Identifier`, author name/email, and copyright notice; do not omit the header on declaration-only files
* header guards shall be named _XLIBRE_XSERVER_<simplified-header-slug>