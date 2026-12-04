# Coupling

Dimension: Coupling. Is the graph of dependencies between the changed modules simple to follow?
High is better.

A tree is simple: each module has one parent, and a change flows one way. A graph with cycles or
hidden links is not.

## Count these facts

1. Imports added: new import lines in the changed files, as module to module edges.
2. Cycle: a path of imports that returns to its start, among the changed modules and the modules
   they import.
3. Fan-in: a module that the change makes imported by 5 or more modules.
4. Fan-out: a changed module that imports 8 or more modules.
5. Hidden link: a dependency that no import shows. Examples are a shared global, a shared file
   path, an event name used in two places, or a string key that two modules must match.
6. Layer break: an import from a low layer, such as a util or a core folder, up to a high layer,
   such as a view or a command.

## Score

- `high`: no cycle, no hidden link, no layer break, and the added edges form a tree. A module has
  one importer among the added edges.
- `low`: any cycle, or 2 or more hidden links, or 2 or more layer breaks, or a fan-in or fan-out
  limit passed by a changed module.
- `medium`: anything else.

## Evidence

Name the worst edge. Example: `cycle: a.py imports b.py imports a.py`.

## Action

- For `medium` or `low`, name the one edge to cut or to invert. Say which module moves, or which
  interface sits between the two modules.
- For `high`, the action is `none`.
