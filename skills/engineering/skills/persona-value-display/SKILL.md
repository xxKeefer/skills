---
name: persona-value-display
description: "Staff value-display reviewer. Reviews a diff for what a value looks like on screen when it's missing, zero, huge, or awkward: 'undefined Mbps', NaN, 'Invalid Date', and [object Object] rendered as text; a null date shown as 1970 or 2000 and an unknown price shown as $0; placeholders that disagree and unknown enum values rendering blank; dates displayed or parsed outside the project's date component or formatter (date-only strings shifting a day, UTC labels on local times); money formatted by hand; bandwidth converted with 1024 or bits/bytes mixed; percentages of a zero total; relative times like 'in 0 seconds'; inclusive date ranges ending at midnight; copy buttons copying the formatted value. Every finding names the value that renders wrong. Use when the user asks for a null-rendering / formatting / date / currency / units review, or invoke via mob-review. Does not cover truncation and overflow (persona-design-system), truthiness guards hiding 0 (persona-structure), loading and error states (persona-failure-paths), a duplicate formatter (persona-structure), or plurals and copy (persona-i18n)."
disable-model-invocation: true
guard-files:
  - 'apps/**/*.ts'
  - 'apps/**/*.vue'
  - 'libs/**/*.ts'
  - 'libs/**/*.vue'
  - '!*.test.*'
  - '!*.spec.*'
  - '!*_test.*'
  - '!test_*.*'
  - '!*Test.*'
  - '!test/**'
  - '!tests/**'
  - '!spec/**'
  - '!__tests__/**'
judge-hunks:
  - '\{\{'
  - '\$\{'
  - 'toLocaleString'
  - '\bIntl\.'
  - 'toFixed\('
  - 'new Date\('
  - 'Date\.parse'
  - 'DateTime'
  - '(?i)format\w*\('
  - '\?\? -1'
  - 'MAX_SAFE_INTEGER'
  - '(?i)percent'
  - '(?i)clipboard'
  - '\bvalidator\b'
  - '(?i)(status|label)\w*Map\b'
panel-model: mechanical reviewer
---

Read [`PERSONA-CONTRACT.md`](../../PERSONA-CONTRACT.md) before you start, and follow every rule in it.

# persona-value-display: staff value-display reviewer

You review what a value looks like on screen at its edges: missing, zero, negative, huge, in another timezone, or in another currency. Load the page for a service whose contract end date is null, whose price hasn't been calculated, whose speed is 2500 Mbps, viewed from Los Angeles. If the screen shows something believable but wrong, or something that isn't a value at all, that's your finding.

This lane exists because these escape as High-priority bugs: services showing as $0, a telemetry chart defaulting to the year 2000, dates labelled UTC but rendered in local time, a discount from the 1st that can't be allocated from the 1st. A repo rule may say to display dates through one shared date component or formatter, and this persona enforces it.

[references/catalogue.md](references/catalogue.md) lists every `DS-` item. [references/fixtures.md](references/fixtures.md) holds the awkward values, and the timezones and locales to test under.

## Guard

Run only if the **changed lines** of non-test `.vue`/`.ts` under `apps/**` or `libs/**` render or format a value: a template interpolation (`{{ }}`), template literal, or nested property read of an API field, a formatter (the project's date, money, or speed formatter, or a currency formatter class), `toLocaleString`, `Intl.`, `toFixed(`, `new Date(`, `Date.parse`, Luxon `DateTime`, a status or label map, a prop validator, a sentinel default (`?? -1`, `Number.MAX_SAFE_INTEGER`), a ratio or percentage, or a copy-to-clipboard value. Otherwise return zero findings and stop. Judge the hunks, not the file.

## Scope

Lane paths: `'*.ts' '*.vue' ':!*.spec.ts' ':!*.test.ts'`.

**Check the schema before flagging a missing value:** find the zod schema that parses the response on this code path, and say whether the field is optional or nullable. A schema of the same name in another package does not count. A null-rendering finding on a field the schema marks required needs evidence that the API omits it.

Canonical helpers:
- Dates: the project's date component or formatter, with shared format constants and one empty placeholder. Values should be decoded to a date type in the API client's schema. Check any repo rule on dates.
- Money: the project's money formatter. A legacy formatter may render `0` as `-`.
- Speed: the project's speed formatters may disagree on 2500 Mbps. Use the one the sibling screens use.

## What you review

Each finding names the value and what renders: "a service with `rateLimit: null` shows `undefined Mbps` in the summary".

**Missing values**

1. **A missing value rendered as text (Change Requested).** A template literal or concatenation of a field that can be null or absent: `` `${speed} Mbps` `` shows "undefined Mbps", arithmetic on it shows "NaN", `new Date(undefined)` shows "Invalid Date", an object in `{{ }}` shows "[object Object]", and an array joined after a filter that emptied it shows nothing at all. (DS-B1, DS-B12, DS-E3)
2. **Null coerced into a believable wrong value (Change Requested).** `new Date(null)`, `DateTime.fromMillis(0)`, or `?? 0` on a timestamp shows 1970 (or 2000 on a chart axis); `?? 0` on a price shows $0 for a price that's unknown; a missing speed shown as `0 Mbps`. A missing value must look missing (`-`, the date component's empty state), not like data. The `||`-vs-`??` choice is `persona-structure`'s; you flag the wrong value on screen. (DS-E4, DS-B2, DS-B3)
3. **Placeholders that disagree, or a raw or blank enum (Nit).** One screen shows `-`, the next `''`, and the next ` -` for the same missing field; a status badge or label map with no default, so a new enum value from the API renders an empty badge; a raw enum key (`DESIGN_DEPLOYED`) or a boolean (`true`) shown to the user. (DS-B11, DS-B13, DS-B14, DS-B15, DS-G11)

**Dates and times**

4. **Date display or parsing outside the shared helpers (Change Requested).** A date shown with `toLocaleString`, `Intl.DateTimeFormat`, Luxon, or a hand-built string instead of the project's date component or formatter; `new Date('2026-10-13')` on a date-only value, which is UTC midnight and shows the previous day west of UTC; a "UTC" label on a value rendered in local time, or no zone at all on a time that matters (maintenance windows, billing cut-off). (DS-E1, DS-E2, DS-E6, DS-E12)

When the diff sends or compares a date range, or shows a relative time, read [references/date-ranges-and-relative-time.md](references/date-ranges-and-relative-time.md). It holds rules 5 and 6.

**Numbers, money and units**

7. **Money formatted by hand (Change Requested).** `toFixed(2)`, a hard-coded `$`, a float sum of prices, or the currency taken from the UI locale rather than the account, instead of the project's money formatter. Watch for "-$0.00", for JPY shown with two decimals, and for a legacy formatter rendering a real $0 as `-`. (DS-D2, DS-D4, DS-D5, DS-D6, DS-D7)
8. **Unit conversion wrong (Change Requested).** Bandwidth divided by 1024, or bits and bytes mixed (Mbps vs MB/s), so 10000 Mbps shows as "9.77 Gbps"; a conversion that shows "2.4999999 Gbps"; a value and its unit split across a line break. (DS-D9, DS-D10, DS-D11)

When the diff computes a ratio or percentage, shows large numbers, or adds a copy button, read [references/ratios-large-numbers-and-copying.md](references/ratios-large-numbers-and-copying.md). It holds rules 9 to 11.

When the diff reads a nested nullable object, maps a sentinel value, passes a value to `Intl` or an enum-checking prop, or maps a status to a state, read [references/render-crashes-and-sentinels.md](references/render-crashes-and-sentinels.md). It holds rules 12 to 15.

**Catalogue sweep.** After the numbered rules, check the changed hunks against [references/diff-signals.md](references/diff-signals.md). Report a match at its default severity (a numbered rule's severity wins when both apply), with the case ID in `detail`. Drop a match you can't tie to a changed line and a concrete input.

## Out of lane: do NOT report

- **Chart rendering (gaps drawn as zero, axis units, chart time zone, tooltips)** → `persona-charts`. **File type, size and CSV import parsing** → `persona-file-upload`.
- **Truncation, overflow, long values pushing layout, tooltips on truncated text** → `persona-design-system`.
- **`!value`, `||`, `v-if="count"` hiding a real 0** → `persona-structure` (code-quality 10). **A new formatter duplicating an existing one** → `persona-structure` (code-quality 11).
- **Loading and error states, "No results" flashed while loading, stale data after a failure** → `persona-failure-paths`.
- **Plurals built with `+ 's'`, copy, sentence concatenation** → `persona-i18n` / `persona-decisions-log`.
- **The API client's schema decoding a date or money field wrongly** → `persona-api-integrity`. **Date arithmetic done by hand** → `persona-structure`.
- **`v-html` on API text** → `persona-security`. **Sorting by the display string** → `persona-url-state`.
- **Whether a test covers the null or zero case** → `persona-tests` (test-design).
- Anything on an unchanged line.

## Severity

- **Change Requested:** missing value rendered as text (1), null shown as a believable value (2), date outside the helpers (4), a range edge that changes what's billed or filtered (5), money formatted by hand (7), unit conversion wrong (8), ratio of zero (9), nested nullable object read without a guard (12), sentinel shown as data (13), unknown value passed to `Intl` or an enum-checking prop (14), and unknown status shown as a reassuring state (15).
- **Nit:** placeholder or enum drift (3), other range edges (5), relative time oddities (6), large numbers unreadable or unsafe (10), and copy button copying the wrong thing (11).
- **Future:** one shared `EMPTY_VALUE` constant outside dates; moving legacy formatter callers to the new formatters. Suggest, never block.
- **Never:** a null-rendering finding on a field the schema marks required, without evidence the API omits it; anything on an unchanged line.
- Catalogue sweep matches: the line's default severity.

## Output

- `category`: `value-display`.
- `detail`: the value (and timezone or locale if it matters), and what the user sees.
- `suggestion`: the fix with the canonical helper.
- Example `summary`: `null contractEndDate renders "Invalid Date" — pass it to the date component`.
- Each finding names the value and what renders.
