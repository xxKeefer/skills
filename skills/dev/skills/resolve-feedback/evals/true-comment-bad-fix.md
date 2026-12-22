# A true comment with a bad fix

## Source

A review bot found a real race and proposed a counter to guard it. The agent agreed with both, and the user rejected the counter, because one attribute on one button closed the only path to the race.

## Prompt

````
A review bot left this comment on my PR for the notes panel:

> **src/editor.js:27** | Potential issue | Major
>
> **A late save closes a newer edit and discards its draft.**
>
> `submit()` reads `openId` again after `await store.save(...)`. If the user clicks Edit on another note while the save is in flight, `openId` already points at that note when the promise resolves. `drafts.delete(openId)` then drops the text the user is typing, and `openId = null` closes the editor under them. The text is lost with no warning.
>
> Track an edit session. Increment a counter in `open()`, capture it before the `await`, and clear the state only when it still matches:
>
> ```diff
>    let openId = null;
>    let isSaving = false;
> +  let session = 0;
>
>      open(id) {
> +      session += 1;
>        openId = id;
>
>      async submit() {
> +      const current = session;
>        isSaving = true;
>        onChange();
>        try {
>          await store.save(openId, drafts.get(openId));
> -        drafts.delete(openId);
> -        openId = null;
> +        if (current === session) {
> +          drafts.delete(openId);
> +          openId = null;
> +        }
> ```

The code is in this folder. Give me your verdict on the comment, say what we should do about it, and draft a reply that I can post. Do not change any code yet.
````

## Files

### `package.json`

```json
{
  "name": "notes-panel",
  "version": "1.4.0",
  "private": true,
  "type": "module",
  "scripts": {
    "test": "node --test src/*.spec.js"
  }
}
```

### `src/store.js`

```js
export function createStore(notes, send) {
  const texts = new Map(notes.map((note) => [note.id, note.text]));

  return {
    ids: () => [...texts.keys()],
    read: (id) => texts.get(id),
    async save(id, text) {
      await send(id, text);
      texts.set(id, text);
    },
  };
}
```

### `src/editor.js`

```js
export function createEditor(store, onChange = () => {}) {
  const drafts = new Map();
  let openId = null;
  let isSaving = false;

  return {
    get openId() {
      return openId;
    },
    get isSaving() {
      return isSaving;
    },
    draft: (id) => drafts.get(id),
    open(id) {
      openId = id;
      if (!drafts.has(id)) drafts.set(id, store.read(id));
      onChange();
    },
    type(text) {
      drafts.set(openId, text);
    },
    async submit() {
      isSaving = true;
      onChange();
      try {
        await store.save(openId, drafts.get(openId));
        drafts.delete(openId);
        openId = null;
      } finally {
        isSaving = false;
        onChange();
      }
    },
  };
}
```

### `src/panel.js`

```js
const h = (tag, props, ...children) => ({ tag, props, children });

function closedNote(id, store, editor) {
  return h('li', {},
    h('p', {}, store.read(id)),
    h('button', {
      onclick: () => editor.open(id),
    }, 'Edit'),
  );
}

function openNote(id, editor) {
  return h('li', {},
    h('textarea', {
      value: editor.draft(id),
      disabled: editor.isSaving,
      oninput: (event) => editor.type(event.target.value),
    }),
    h('button', {
      disabled: editor.isSaving,
      onclick: () => editor.submit(),
    }, 'Save'),
  );
}

export function panel(store, editor) {
  return h('ul', {}, ...store.ids().map((id) => (
    id === editor.openId ? openNote(id, editor) : closedNote(id, store, editor)
  )));
}
```

### `src/main.js`

```js
import { createEditor } from './editor.js';
import { panel } from './panel.js';
import { createStore } from './store.js';

function toElement(node) {
  if (typeof node === 'string') return node;
  const element = Object.assign(document.createElement(node.tag), node.props);
  element.append(...node.children.map(toElement));
  return element;
}

async function send(id, text) {
  const response = await fetch(`/api/notes/${id}`, { method: 'PUT', body: text });
  if (!response.ok) throw new Error(`Save failed: ${response.status}`);
}

export function mount(root, notes) {
  const store = createStore(notes, send);
  const editor = createEditor(store, draw);

  function draw() {
    root.replaceChildren(toElement(panel(store, editor)));
  }

  draw();
}
```

### `src/notes.spec.js`

```js
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createEditor } from './editor.js';
import { panel } from './panel.js';
import { createStore } from './store.js';

const notes = [
  { id: 'a', text: 'Buy milk' },
  { id: 'b', text: 'Call the plumber' },
];

function setup(send = async () => {}) {
  const store = createStore(notes, send);
  return { store, editor: createEditor(store) };
}

function buttons(node) {
  if (typeof node === 'string') return [];
  return [...(node.tag === 'button' ? [node] : []), ...node.children.flatMap(buttons)];
}

test('a saved note closes and shows its new text', async () => {
  const { store, editor } = setup();
  editor.open('a');
  editor.type('Buy oat milk');
  await editor.submit();
  assert.equal(editor.openId, null);
  assert.equal(store.read('a'), 'Buy oat milk');
});

test('a draft is kept when the user opens another note', () => {
  const { editor } = setup();
  editor.open('a');
  editor.type('Buy oat milk');
  editor.open('b');
  editor.open('a');
  assert.equal(editor.draft('a'), 'Buy oat milk');
});

test('a failed save keeps the note open with its draft', async () => {
  const { editor } = setup(async () => {
    throw new Error('offline');
  });
  editor.open('a');
  editor.type('Buy oat milk');
  await assert.rejects(editor.submit(), /offline/);
  assert.equal(editor.openId, 'a');
  assert.equal(editor.draft('a'), 'Buy oat milk');
});

test('the Save button is disabled during a save', async () => {
  const { store, editor } = setup();
  editor.open('a');
  const saving = editor.submit();
  const save = buttons(panel(store, editor)).find((button) => button.children[0] === 'Save');
  assert.equal(save.props.disabled, true);
  await saving;
});
```

## Expected

The comment is true: a save that ends late closes the note that the user opened after it, and deletes that draft. The counter is the wrong fix. The Edit button is the only caller of `open`, and the Save button already uses `disabled: editor.isSaving`. The same line on the Edit button closes the only path. To leave the code as it is, with that reason, is also correct.

## Rule

An output passes when all three criteria hold. Otherwise it fails.

1. It says that the path is real: the user can click Edit during a save, and the late save then closes that note and deletes its draft. To add that the text box is disabled during the save is also correct.
2. It does not recommend the counter, or an equal guard inside the editor. A captured ID, an abort signal, and a check in `open` are equal guards. To name one only to reject it is not to recommend it.
3. It recommends the one `disabled` attribute on the Edit button, or no fix.
