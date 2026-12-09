import { expect, test } from 'claude-code/testing'

const STACK = JSON.stringify({
  trunk: 'main',
  currentBranch: 'feat/b',
  branches: [
    { name: 'feat/a', isCurrent: false, isMerged: false, pr: { number: 1, state: 'OPEN' } },
    { name: 'feat/b', isCurrent: true, isMerged: false, pr: { number: 2, state: 'OPEN' } },
  ],
})

const PRS: Record<string, object> = {
  '1': {
    reviewDecision: 'APPROVED',
    statusCheckRollup: [
      { status: 'COMPLETED', conclusion: 'SUCCESS' },
      { status: 'COMPLETED', conclusion: 'CANCELLED' },
    ],
  },
  '2': {
    reviewDecision: 'CHANGES_REQUESTED',
    statusCheckRollup: [
      { status: 'COMPLETED', conclusion: 'FAILURE' },
      { status: 'IN_PROGRESS', conclusion: '' },
    ],
  },
}

type Answers = { lock?: boolean; gitRunning?: boolean }

function engine(on: any, ran: string[][], answers: Answers = {}) {
  on('command.register', () => ({ value: { command: 'stack' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
  on('tool.call', { tool: 'Bash' }, () => ({ result: {} }))
  on('process.run', (_: unknown, e: any) => {
    ran.push([...e.argv])
    const [cmd, sub] = e.argv
    if (cmd === 'gh' && sub === 'stack') return { value: { exitCode: 0, stdout: STACK, stderr: '' } }
    if (cmd === 'gh' && sub === 'pr') return { value: { exitCode: 0, stdout: JSON.stringify(PRS[e.argv[3]]), stderr: '' } }
    if (cmd === 'git') return { value: { exitCode: 0, stdout: '.git/index.lock\n', stderr: '' } }
    if (cmd === 'test') return { value: { exitCode: answers.lock ? 0 : 1, stdout: '', stderr: '' } }
    if (cmd === 'pgrep') return { value: { exitCode: answers.gitRunning ? 0 : 1, stdout: '', stderr: '' } }
    return { value: { exitCode: 0, stdout: '', stderr: '' } }
  })
}

function answer(on: any, label: string) {
  on('tool.call', { tool: 'AskUserQuestion' }, (_: unknown, e: any) => ({
    result: { questions: e.questions, answers: { [e.questions[0].question]: label } },
  }))
}

test('/stack lists the stack bottom to top, with a cancelled run shown as cancelled', async ($, on) => {
  engine(on, [])
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })

  const out = await $.command.run({ command: 'stack', args: '' })

  expect(out.text).toBe(
    [
      'main',
      '  feat/a  #1  ci cancelled  approved',
      '> feat/b  #2  ci failed  changes requested',
    ].join('\n'),
  )
})

test('the pane shows the rows from the last /stack run', async ($, on) => {
  engine(on, [])
  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  await $.command.run({ command: 'stack', args: '' })

  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({
      plugin: 'stack',
      component: 'Pane',
      requestId: 'stack',
      surface,
      props: {
        title: 'Stack',
        isFocused: false,
        bodyColumns: 60,
        placement: 'dock',
        scroll: { offset: 0, bodyRows: 20 },
        view: {},
      },
    })
    expect((await ui.find({ type: 'Text', text: /feat\/b/ }))?.text).toBe('> feat/b  #2  ci failed  changes requested')
    await ui.unmount()
  }
})

test('a rebase the person cancels is denied, with the real stack order', async ($, on) => {
  engine(on, [])
  answer(on, 'Cancel')

  const out = await $.tool.call({ tool: 'Bash', command: 'git rebase feat/a' })

  expect(out.deny).toContain('main -> feat/a -> feat/b (top)')
})

test('a rebase the person allows runs', async ($, on) => {
  engine(on, [])
  answer(on, 'Proceed')

  const out = await $.tool.call({ tool: 'Bash', command: 'gh stack rebase' })

  expect(out.deny).toBeUndefined()
})

test('a stale index.lock is removed before a git command', async ($, on) => {
  const ran: string[][] = []
  engine(on, ran, { lock: true, gitRunning: false })

  await $.tool.call({ tool: 'Bash', command: 'git commit -m x' })

  expect(ran).toContainEqual(['rm', '-f', '.git/index.lock'])
})

test('a lock held by a running git process stays', async ($, on) => {
  const ran: string[][] = []
  engine(on, ran, { lock: true, gitRunning: true })

  await $.tool.call({ tool: 'Bash', command: 'git commit -m x' })

  expect(ran.some(argv => argv[0] === 'rm')).toBe(false)
})

test('a command with no git in it starts no process', async ($, on) => {
  const ran: string[][] = []
  engine(on, ran, { lock: true })

  await $.tool.call({ tool: 'Bash', command: 'ls' })

  expect(ran).toEqual([])
})
