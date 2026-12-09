import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Row } from '../types'

const PANE = 'stack'
const rows = atom({ plugin: 'stack', key: 'rows' } as const, [], { shape: 'rows-1' })

const REBASE = /\b(git\s+rebase|gh\s+stack\s+rebase)\b/
const GIT = /(^|[\s;&|(])git\s/

type Branch = { name: string; isCurrent: boolean; isMerged: boolean; pr?: { number: number } }
type Stack = { trunk: string; branches: Branch[] }
type Check = { status?: string; conclusion?: string; state?: string }

function ciState(checks: Check[]): string {
  const outcomes = checks.map(c => (c.conclusion || c.state || c.status || '').toUpperCase())
  if (outcomes.some(o => ['FAILURE', 'ERROR', 'TIMED_OUT', 'STARTUP_FAILURE'].includes(o))) return 'failed'
  if (outcomes.some(o => ['', 'PENDING', 'QUEUED', 'IN_PROGRESS', 'EXPECTED', 'WAITING'].includes(o))) return 'running'
  if (outcomes.some(o => o === 'CANCELLED')) return 'cancelled'
  return checks.length ? 'passed' : 'none'
}

function line(row: Row): string {
  return `${row.isCurrent ? '>' : ' '} ${row.branch}  ${row.pr}  ci ${row.ci}  ${row.review}`
}

async function stack($: EngineInterface): Promise<Stack | undefined> {
  const out = await $.process.run(['gh', 'stack', 'view', '--json'])
  return out.exitCode === 0 ? JSON.parse(out.stdout) : undefined
}

async function load($: EngineInterface): Promise<{ trunk: string; list: Row[] } | undefined> {
  const found = await stack($)
  if (!found) return undefined
  const list: Row[] = []
  for (const b of found.branches) {
    if (b.isMerged || !b.pr) {
      list.push({ branch: b.name, pr: b.pr ? `#${b.pr.number}` : 'no PR', ci: b.isMerged ? 'merged' : 'none', review: '', isCurrent: b.isCurrent })
      continue
    }
    const out = await $.process.run(['gh', 'pr', 'view', String(b.pr.number), '--json', 'statusCheckRollup,reviewDecision'])
    const pr = out.exitCode === 0 ? JSON.parse(out.stdout) : { statusCheckRollup: [], reviewDecision: '' }
    list.push({
      branch: b.name,
      pr: `#${b.pr.number}`,
      ci: ciState(pr.statusCheckRollup ?? []),
      review: (pr.reviewDecision || 'no review').toLowerCase().replaceAll('_', ' '),
      isCurrent: b.isCurrent,
    })
  }
  return { trunk: found.trunk, list }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'stack', description: 'Show the gh stack with CI and review state, in a pane' })
    return next(e)
  })

  on('command.run', { command: 'stack' }, async $ => {
    const loaded = await load($)
    if (!loaded) return { text: 'No gh stack here.' }
    await update($, rows, () => loaded.list)
    void $.ui.open({ id: PANE, title: 'Stack' })
    return { text: [loaded.trunk, ...loaded.list.map(line)].join('\n') }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const list = await read($, rows)
    return (
      <Box flexDirection="column">
        {list.length === 0 && <Text dimColor>Run /stack to load the stack.</Text>}
        {list.map(row => (
          <Text bold={row.isCurrent} color={row.ci === 'failed' ? 'red' : undefined}>
            {line(row)}
          </Text>
        ))}
      </Box>
    )
  })

  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    if (!REBASE.test(e.command)) return next(e)
    const found = await stack($)
    if (!found) return next(e)
    const order = [found.trunk, ...found.branches.filter(b => !b.isMerged).map(b => b.name)]
    const shown = `${order.join(' -> ')} (top)`
    const choice = await $.ui
      .ask(`Rebase with "${e.command}"? Stack order: ${shown}`, ['Proceed', 'Cancel'])
      .catch(() => 'Cancel')
    return choice === 'Proceed'
      ? next(e)
      : { deny: `${$.plugin.name}: rebase cancelled. The real stack order is ${shown}.` }
  })

  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    if (!GIT.test(` ${e.command}`)) return next(e)
    const path = await $.process.run(['git', 'rev-parse', '--git-path', 'index.lock'])
    const lock = path.stdout.trim()
    if (path.exitCode === 0 && lock) {
      const exists = await $.process.run(['test', '-e', lock])
      const busy = await $.process.run(['pgrep', '-x', 'git'])
      if (exists.exitCode === 0 && busy.exitCode !== 0) {
        await $.process.run(['rm', '-f', lock])
        $.ui.toast(`Removed a stale ${lock}`)
      }
    }
    return next(e)
  })
}
