"""Harbor adapter for KaroX 6 (`karox6` wheel), next to karo_agent.py (KaroX 5).

Same contract as hard12_agents.py: model traffic only through the in-container
loopback relay (127.0.0.1:14000 -> race gateway) that the task entrypoint starts;
only the local gateway key enters the container (env RACE_GATEWAY_KEY, read by
KaroX through --api-key-env, never on a command line). Sampling is enforced by
the gateway profile, identical for every arm.

    harbor run -a ".../karox6_agent.py:KaroX6@" ...

KaroX 6 keeps its sessions under /logs/agent/karox6 (collected with the trial):
the JSON event stream is /logs/agent/karox6.jsonl and every run end leaves a
snapshot of the changed files in sessions/<id>/submissions/NN for snapverify.
"""
from __future__ import annotations

import json
import shlex
from pathlib import Path
from typing import Annotated, override

from pydantic import Field

try:  # inside Harbor (WSL / CI)
    from harbor.agents.installed.base import BaseInstalledAgent
    from harbor.agents.options import Cli, InstalledAgentOptions
    from harbor.environments.base import BaseEnvironment
    from harbor.models.agent.context import AgentContext
except ImportError as exc:  # keep importable for offline tests
    _IMPORT_ERROR = exc

    class BaseInstalledAgent:  # type: ignore[no-redef]
        def __init_subclass__(cls, **kwargs):
            raise ImportError(f"harbor is not importable on this host: {_IMPORT_ERROR}")

    class InstalledAgentOptions:  # type: ignore[no-redef]
        pass

    def Cli(*_args, **_kwargs):  # type: ignore[no-redef]  # noqa: N802
        return None


GATEWAY_BASE = "http://127.0.0.1:14000/v1"
KEY_ENV = "RACE_GATEWAY_KEY"
VENV = "/tmp/karox6-venv"
PY = VENV + "/bin/python"
HOME = "/logs/agent/karox6"
EVENTS = "/logs/agent/karox6.jsonl"
STDERR = "/logs/agent/karox6.stderr.txt"
LOGS = "/logs/agent"

#: A venv for KaroX only (the task's own python stays untouched). KaroX 6 needs
#: Python >= 3.12: older images get a standalone 3.12 through uv. Images without
#: ensurepip get a bare venv plus pip from the uploaded pip wheel (pip runs from its
#: own wheel and carries its own CA bundle: images without system CA certs failed
#: to fetch get-pip.py).
INSTALL = r"""
set -euo pipefail
mkvenv() {
  python3 -m venv "$1" >/dev/null 2>&1 || {
    rm -rf "$1" && python3 -m venv --without-pip "$1" &&
    "$1/bin/python" {pipwhl}/pip install --quiet --no-index {pipwhl}
  }
}
if python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))'; then
  mkvenv {venv}
  # pip's own CA bundle for both its certifi path and truststore (OpenSSL reads
  # SSL_CERT_FILE): some images have no system CA certificates.
  CA=$({py} -c 'import pip._vendor.certifi as c; print(c.where())') &&
    export PIP_CERT="$CA" SSL_CERT_FILE="$CA"
else
  mkvenv /tmp/karox6-uv && /tmp/karox6-uv/bin/python -m pip install --quiet uv &&
  /tmp/karox6-uv/bin/uv venv --quiet --seed --python 3.12 {venv}
fi
{py} -m pip install --quiet --force-reinstall {wheel}
{py} -m karox6 --version
"""


INTERVIEW = (
    "The task is over. Do not call any tools now; answer in plain text only. This is "
    "feedback for the developers of the agent harness you just worked in (KaroX), not a "
    "grade. Briefly: 1) Which tools did you use most, and why those rather than the other "
    "available tools (read, edit, write, grep, glob, bash)? 2) What in the tools, their "
    "descriptions or the instructions slowed you down, confused you or was missing? "
    "3) Which single change to the harness would have helped you most?"
)


class KaroX6Options(InstalledAgentOptions):
    wheel_path: Annotated[str | None, Cli("--wheel-path")] = Field(
        default=None, description="Host path of the karox6 wheel to install in the container."
    )
    model_alias: Annotated[str, Cli("--model-alias")] = Field(
        default="hard12-karox6", description="Gateway model alias (per-arm accounting)."
    )
    task_dir: Annotated[str | None, Cli("--task-dir")] = Field(
        default="/app", description="Working directory of the task inside the container."
    )
    max_seconds: Annotated[int | None, Cli("--max-seconds")] = Field(
        default=None, description="Wall-clock budget for karox run (task timeout minus wrap-up)."
    )
    max_steps: Annotated[int | None, Cli("--max-steps")] = Field(
        default=None, description="Model-call budget for karox run."
    )
    context_window: Annotated[int, Cli("--context-window")] = Field(
        default=1048576, description="Context window of the served model (gateway model_info)."
    )
    max_output_tokens: Annotated[int, Cli("--max-output-tokens")] = Field(
        default=32768, description="Output token cap (the gateway profile enforces the same)."
    )
    extra_flags: Annotated[str | None, Cli("--extra-flags")] = Field(
        default=None, description="Extra `karox run` flags for A/B arms (shell words)."
    )
    interview: Annotated[bool, Cli("--interview")] = Field(
        default=False,
        description="After the run, ask the model (same session, own gateway alias so the arm's "
        "accounting stays clean) why it chose its tools and what KaroX lacked. The workspace "
        "is snapshotted first and restored if the interview changed anything.",
    )


class KaroX6(BaseInstalledAgent):
    """Run KaroX 6 headless inside a Harbor task container."""

    options_model = KaroX6Options

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        wheel = getattr(self.options, "wheel_path", None)
        self._wheel_path = Path(wheel) if wheel else None

    @staticmethod
    @override
    def name() -> str:
        return "karox6-hard12"

    @override
    def get_version_command(self) -> str | None:
        return f"{PY} -m karox6 --version"

    @override
    async def install(self, environment: BaseEnvironment) -> None:
        if not self._wheel_path or not self._wheel_path.is_file():
            raise RuntimeError(f"karox6 wheel not found: {self._wheel_path}")
        await self.ensure_system_dependencies(environment, ("python3",))
        target = "/tmp/" + self._wheel_path.name  # pip checks the basename against metadata
        await environment.upload_file(str(self._wheel_path), target)
        pips = sorted(self._wheel_path.parent.glob("pip-*-py3-none-any.whl"))
        if not pips:
            raise RuntimeError(f"no pip wheel next to {self._wheel_path}")
        pip_target = "/tmp/" + pips[-1].name
        await environment.upload_file(str(pips[-1]), pip_target)
        if environment.default_user is not None:
            await self.exec_as_root(
                environment,
                command=f"chown {shlex.quote(str(environment.default_user))} "
                f"{shlex.quote(target)} {shlex.quote(pip_target)}",
            )
        script = (INSTALL.replace("{venv}", VENV).replace("{py}", PY)
                  .replace("{pipwhl}", shlex.quote(pip_target)))
        await self.exec_as_agent(
            environment, command=script.replace("{wheel}", shlex.quote(target))
        )

    def build_command(self, instruction: str) -> str:
        options: KaroX6Options = self.options  # type: ignore[assignment]
        task_dir = shlex.quote(options.task_dir or "/app")
        flags = [
            "--json",
            "--provider", "openai-chat",
            "--base-url", GATEWAY_BASE,
            "--api-key-env", KEY_ENV,
            "--model", shlex.quote(options.model_alias),
            *(["--context-window", str(int(options.context_window))] if options.context_window else []),
            *(["--max-output-tokens", str(int(options.max_output_tokens))] if options.max_output_tokens else []),
            "--home", HOME,
            "--cwd", task_dir,
            "--approve-dangerous", "deny",
        ]
        if options.max_seconds is not None:
            flags += ["--max-seconds", str(int(options.max_seconds))]
        if options.max_steps is not None:
            flags += ["--max-steps", str(int(options.max_steps))]
        if options.extra_flags:
            flags += [shlex.quote(word) for word in shlex.split(options.extra_flags)]
        return (
            f"mkdir -p {HOME} && cd {task_dir} && "
            f"{PY} -m karox6 run {' '.join(flags)} -- {shlex.quote(instruction)} "
            f"</dev/null 2>{STDERR} | stdbuf -oL tee {EVENTS}"
        )

    @override
    async def run(
        self, instruction: str, environment: BaseEnvironment, context: AgentContext
    ) -> None:
        key = (getattr(self, "_extra_env", None) or {}).get(KEY_ENV, "")
        if not key:
            raise ValueError(f"{KEY_ENV} missing: pass it via agents[].env")
        await self.exec_as_agent(
            environment, env={KEY_ENV: key}, command=self.build_command(instruction)
        )
        options: KaroX6Options = self.options  # type: ignore[assignment]
        if options.interview:
            await self.exec_as_agent(
                environment, env={KEY_ENV: key}, command=self.interview_command()
            )

    def interview_command(self) -> str:
        """One resumed turn with a neutral feedback question; never changes the result:
        the task directory is copied first and put back if the turn touched it."""
        options: KaroX6Options = self.options  # type: ignore[assignment]
        task_dir = shlex.quote(options.task_dir or "/app")
        flags = [
            "--json", "--provider", "openai-chat", "--base-url", GATEWAY_BASE,
            "--api-key-env", KEY_ENV, "--model", "hard12-interview",
            "--context-window", str(int(options.context_window)),
            "--max-output-tokens", str(int(options.max_output_tokens)),
            "--home", HOME, "--cwd", task_dir, "--approve-dangerous", "deny",
            "--resume", "last", "--max-steps", "2", "--max-seconds", "90",
        ]
        snap = "/tmp/karox6-interview-snapshot"
        return (
            f"rm -rf {snap} && cp -a {task_dir} {snap} && cd {task_dir} && "
            f"timeout 100 {PY} -m karox6 run {' '.join(flags)} -- {shlex.quote(INTERVIEW)} "
            f"</dev/null 2>>{STDERR} > {LOGS}/interview.jsonl; "
            f"if ! diff -rq {snap} {task_dir} >/dev/null 2>&1; then "
            f"echo restored > {LOGS}/interview-restored.txt; "
            f"find {task_dir} -mindepth 1 -maxdepth 1 -exec rm -rf {{}} + && "
            f"cp -a {snap}/. {task_dir}/; fi; rm -rf {snap}; true"
        )

    @override
    def populate_context_post_run(self, context: AgentContext) -> None:
        """Token usage from the run_finished event (KaroX's own count; the gateway audit
        stays the source of truth for the report)."""
        path = self.logs_dir / "karox6.jsonl"
        if not path.exists():
            return
        usage = None
        for line in path.read_text(errors="replace").splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if isinstance(event, dict) and event.get("type") == "run_finished":
                usage = event.get("usage") or {}
        if usage:
            context.n_input_tokens = int(usage.get("input_tokens") or 0)
            context.n_cache_tokens = int(usage.get("cached_tokens") or 0)
            context.n_output_tokens = int(usage.get("output_tokens") or 0)


class KaroX6B(KaroX6):
    """The same agent as a second arm (A/B variant flags or wheel) in the same job."""

    @staticmethod
    @override
    def name() -> str:
        return "karox6b-hard12"
