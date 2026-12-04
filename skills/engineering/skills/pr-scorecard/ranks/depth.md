# Depth

Dimension: Depth. Does a small interface hide a lot of behaviour? High is better.

A deep module has few exports and much hidden work. A thin module has about as many exports as
lines of work, and it adds a name without hiding a decision.

## Count these facts

1. New modules: files or classes that the change adds. For each, count its exports and its lines.
2. Thin module: a new module with 3 or more exports and under 30 lines, or one that only forwards
   calls to another module.
3. Export change: for each changed module, exports at head minus exports at base, with the
   behaviour kept.
4. Fit: a new module whose concept a nearby module could hold with no new export.
5. Pass-through: a function that only calls another function with the same arguments.

## Score

- `high`: no thin module, no pass-through, and the exports of changed modules stay the same or
  fall while the behaviour stays.
- `low`: 2 or more thin modules, or 3 or more pass-throughs, or exports rise by 5 or more with no
  new behaviour behind them.
- `medium`: anything else.

A change with no new module and no export change scores `high`.

## Evidence

Give the counts and the worst case. Example: `2 new files, 1 thin: utils/x.ts, 4 exports, 18
lines`.

## Action

- For `medium` or `low`, name the one merge that gives the most depth. Say which module takes the
  concept of which thin module, and which exports go.
- For `high`, the action is `none`.
