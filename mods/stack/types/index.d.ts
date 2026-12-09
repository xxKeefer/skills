export type Row = { branch: string; pr: string; ci: string; review: string; isCurrent: boolean }

declare module 'claude-code' {
  interface PluginState {
    stack: { rows: Shaped<Row[]> }
  }
}
