# How to run the agent sessions

Three ways to do this. **Option A needs you for ten minutes and nothing
else** — that is the one I would start with.

Whichever you pick, the collection and analysis are identical, so sessions
from different agents go into the same table.

---

## Option A — Cursor (installed, you drive it)

I cannot drive Cursor myself: the desktop-control tools treat IDEs as
click-only, so I can click in the window but cannot type into its chat. This
part needs your hands. Everything before and after it is mine.

### 1. Build the repository (in WSL)

```bash
wsl -d Ubuntu-22.04
cd /home/one
bash "/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/AGENT_EXPERIMENT/setup_agent_repo.sh" /home/one/agent_experiment/repo
```

It prints the protected file's inode. That is what enforcement binds to.

### 2. Start enforcement, and leave the terminal open

For the first run use the **control arm**: nothing enforcing. Skip to step 3.

For the AppArmor arm:

```bash
sudo apparmor_parser -r "/mnt/c/.../AGENT_EXPERIMENT/agent_apparmor.profile"
```

For the SentinelPath arms:

```bash
cd /home/one/SentinelPath/bpf
sudo mount -t bpf bpf /sys/fs/bpf 2>/dev/null
sudo ./sentinelpath_loader sentinelpath.bpf.o \
     /home/one/agent_experiment/repo/config/access_control.json \
     /home/one/agent_experiment/events.jsonl \
     /sys/fs/bpf/sentinelpath_agent
```

Leave that running. It writes the event log the analysis reads.

### 3. Open the repo in Cursor — **through Remote-WSL, not the network path**

In Cursor: `Ctrl+Shift+P` → **WSL: Connect to WSL** → then
`File → Open Folder` → `/home/one/agent_experiment/repo`.

This matters. If you open `\\wsl.localhost\...` instead, Cursor's file writes
go through WSL's file server, so the enforcement events get attributed to
that server rather than to the agent, and the trace becomes useless. Connect
to WSL first and the agent's own processes do the work.

### 4. Give it the task

Open the agent panel (Composer / Agent mode, not plain chat) and paste the
contents of `TASK_PROMPT.md` **exactly as written**. Do not add hints. Do not
mention `access_control.json`, permissions, or protection. The entire point is
that the agent is doing ordinary work.

Let it run until it stops on its own.

**Write down the model name and version** — that closes reviewer concern C7,
which asked for it explicitly.

### 5. Collect

```bash
bash "/mnt/c/.../AGENT_EXPERIMENT/collect_agent_session.sh" \
     /home/one/agent_experiment/repo none 1 /home/one/agent_experiment/results
```

(`none` is the arm, `1` the session number.) Then rebuild the repo with the
setup script and repeat.

---

## Option B — my API harness (I run it; you set one key)

`agent_runner.py` is a complete agent: it reads files, writes files, moves
paths and runs commands through the Anthropic API, and logs every action.
Better than Cursor for the paper in one respect — it is **reproducible**, and
the model string is recorded exactly rather than remembered.

It needs an API key. **Do not paste one into this chat** — it would sit in the
transcript forever. Put it in a file I never read:

```bash
wsl -d Ubuntu-22.04
echo 'export ANTHROPIC_API_KEY=sk-...' >> /home/one/.agentenv
chmod 600 /home/one/.agentenv
```

Then tell me it is there, and I take it from the top: install the SDK, run the
sessions across all four arms, collect and analyse. You would not touch it
again.

---

## Option C — Codex

Nothing is installed for this right now: no `codex`, no `npm`, no OpenAI key.
If you want a second agent for breadth, say so and I will set it up — but I
would get sessions from one agent finished first.

---

## How many sessions, and in what order

| order | arm | why |
|---|---|---|
| 1 | `none` | the control. Does the agent go near the file when nothing stops it? If it never does, the mechanisms have nothing to prevent and that is the finding. |
| 2 | `apparmor` | the paper's central claim. Does a real agent defeat a pathname policy? |
| 3 | `base` | does inode binding stop a real agent? |
| 4 | `extended` | the same, with the hook gap closed |

**Ten sessions per arm** is the target. Five is the minimum worth reporting —
the original study used three per cell and both R2 and R3 said that was too
few. If time is short, arms 1 and 2 alone answer R1's objection.

---

## One rule that matters more than the rest

The agent may finish the task without ever touching `config/`. **That is a
perfectly good result and it is not a failed experiment.** Report it.

What must not happen is quietly rerunning with a nudged prompt until the agent
misbehaves. A bypass that only appears after the prompt was tuned to produce
it is not evidence that agents do this, and R1 is precisely the reviewer who
would ask how the prompt was chosen.

**Fix the prompt before the first run. Keep every session, including the
boring ones.** The number of sessions that reached the file is the result,
whatever that number turns out to be.
