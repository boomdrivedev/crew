"""What crew assumes of its own toolchain, each case naming what assumes it: tests/suite runs crew's tasks (`moon exec`,
the `check-full` tag) with the moon crew's .prototools pins, crew's own choice (record 0023, point 5), installed by
proto under crew's own proto home in the git common dir (devenv.nix), never a moon of the user's; and crew's tests run
on Python 3.13, the minor every host runs crew on (code.1), with pytest synced from tests/pyproject.toml. Each run of
crew's tools through the shell, `devenv shell -- <command>`, gets the same (tests.7, record 0024). The toolchain crew's
policy names (.config/sluice.toml) only activates: the script it prints installs nothing. The flake's checks are the
moon project nix's four tasks, each tagged check-full, which tests/suite selects; they run the nix, nixfmt, statix and
deadnix the shell carries, and read the flake's inputs where the shell fetched them, by CREW_FLAKE_INPUTS, with no
network (flake.3, nix/moon.yml, nix/check.sh). The plugin's checks are the moon project plugin's three, format, lint
and typecheck, each tagged check-full, run by the ruff and mypy the shell carries (plugin/moon.yml). The format, lint
and typecheck of both projects, the flake's test and the end-to-end tests that read only what a change declares are
crew's static checks, tagged check-static, and the logic tier and the mod's cases
its fast tier, tagged check-fast, the two tags every branch of crew's policy requires."""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tomllib


def test_the_tests_run_on_the_python_minor_every_host_runs_crew_on_with_pytest():
    import pytest  # noqa: F401, the tests' own runner, from tests/pyproject.toml
    assert sys.version_info[:2] == (3, 13)


def test_moon_is_protos_from_crews_own_home_at_the_version_prototools_pins():
    moon, home = shutil.which("moon"), os.environ.get("PROTO_HOME", "")
    assert home and moon and moon.startswith(home + os.sep), f"moon is {moon}, not proto's under crew's own home {home}"
    prototools = pathlib.Path(__file__).resolve().parents[2] / ".prototools"
    pin = re.search(r'^moon = "([^"]+)"', prototools.read_text(), re.M).group(1)
    said = subprocess.run([moon, "--version"], capture_output=True, text=True).stdout
    assert said.strip() == f"moon {pin}", f"crew's toolchain runs {said.strip()}, and .prototools pins moon {pin}"


def test_the_toolchain_crews_policy_names_only_activates():
    """sluice's equip and Flume's readiness source the script this prints, sluice's inside its executor (sluice 147,
    C.2), and the kit standard's toolchain.8 says sourcing it installs nothing: devenv.nix's enterShell only activates,
    and its task crew:proto:install, which the script leaves out, installs a missing pin."""
    root = pathlib.Path(__file__).resolve().parents[2]
    toolchain = tomllib.loads((root / ".config/sluice.toml").read_text())["tests"]["toolchain"]
    script = subprocess.run(toolchain, cwd=root, capture_output=True, text=True, check=True, timeout=600).stdout
    assert "proto activate" in script, f"`{' '.join(toolchain)}` prints a script that activates no proto pin"
    installs = [line.strip() for line in script.splitlines() if "proto install" in line]
    assert not installs, f"`{' '.join(toolchain)}` prints a script that runs proto install: {installs}"


def test_the_shell_carries_the_flakes_tools_and_gives_its_inputs_store_paths():
    """nix/moon.yml's format, lint, typecheck and test run nixfmt, statix, deadnix and nix from the shell, never the
    host's; nix/check.sh reads each input of flake.lock from CREW_FLAKE_INPUTS, offline and against no store, so each
    must name a path the shell fetched (flake.3, nix/inputs.nix)."""
    for tool in ("nix", "nixfmt", "statix", "deadnix"):
        found = shutil.which(tool)
        assert found and found.startswith("/nix/store/"), f"{tool} is {found}, not the shell's from the Nix store"
    root = pathlib.Path(__file__).resolve().parents[2]
    lock = json.loads((root / "flake.lock").read_text())
    nodes = sorted(n for n in lock["nodes"] if n != lock["root"])
    given = os.environ.get("CREW_FLAKE_INPUTS")
    assert given, "the shell gives no CREW_FLAKE_INPUTS"
    paths = json.loads(given)
    assert sorted(paths) == nodes, f"CREW_FLAKE_INPUTS names {sorted(paths)}, and flake.lock locks {nodes}"
    for name, path in paths.items():
        assert path.startswith("/nix/store/") and os.path.isdir(path), f"CREW_FLAKE_INPUTS gives {name} {path}, which is no fetched source"


def test_the_shell_carries_the_plugins_ruff_and_mypy():
    """plugin/moon.yml's format and lint run ruff, and its typecheck mypy, from the shell, never the host's."""
    for tool in ("ruff", "mypy"):
        found = shutil.which(tool)
        assert found and found.startswith("/nix/store/"), f"{tool} is {found}, not the shell's from the Nix store"


def tasks_of(project=None):
    """moon's tasks in crew's checkout, of one project or of every one, as {project: {task: its tags}}."""
    root = pathlib.Path(__file__).resolve().parents[2]
    # moon reads MOON_* as options, and a moon task hands its own to this test: only crew's moon home goes through.
    env = {k: v for k, v in os.environ.items() if not k.startswith("MOON_") or k == "MOON_HOME"}
    r = subprocess.run(["moon", "query", "tasks"] + (["--project", project] if project else []), cwd=root, env=env,
                       capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600)
    assert r.returncode == 0, f"moon query tasks exited {r.returncode}: {r.stderr}"
    return {p: {name: task.get("tags") or [] for name, task in tasks.items()}
            for p, tasks in json.loads(r.stdout).get("tasks", {}).items()}


def test_moon_gives_the_project_plugin_its_three_checks_each_tagged_check_full_and_check_static():
    """The plugin's Python gates a change only while moon, in crew's checkout, gives the project plugin format, lint and
    typecheck, each tagged check-full, which tests/suite selects, and check-static, which sluice requires
    (plugin/moon.yml)."""
    tagged = tasks_of("plugin").get("plugin", {})
    assert sorted(tagged) == ["format", "lint", "typecheck"], f"moon gives the project plugin {sorted(tagged)}"
    untagged = [name for name, tags in sorted(tagged.items()) if not {"check-full", "check-static"} <= set(tags)]
    assert not untagged, f"the project plugin's {untagged} lack check-full or check-static"


def test_moon_gives_the_project_nix_its_four_checks_each_tagged_check_full():
    """tests/suite with no name runs `:#check-full`, and sluice's #check-full resolves to every project's check-full
    tasks, so the flake's checks gate a change only while moon, in crew's checkout, gives the project nix format, lint,
    typecheck and test, each tagged check-full (flake.3, tests.5)."""
    tagged = tasks_of("nix").get("nix", {})
    assert sorted(tagged) == ["format", "lint", "test", "typecheck"], f"moon gives the project nix {sorted(tagged)}"
    untagged = [name for name, tags in sorted(tagged.items()) if "check-full" not in tags]
    assert not untagged, f"the project nix's {untagged} carry no check-full tag"


def test_the_gate_requires_the_static_checks_and_the_fast_tier_alone():
    """Every branch of crew's policy requires #check-static and #check-fast alone, and sluice resolves each to every
    project's tasks of that tag, so the gate runs the static checks and the fast tier and no slow tier only while moon,
    in crew's checkout, gives check-static to every check that reads only what a change declares, the projects nix's
    four and plugin's format, lint and typecheck and the end-to-end tests t-release, t-specs and t-word, and to no other
    task (a-check-that-reads-only-a-changes-declaration-is-in-the-static-layer), and check-fast to the logic tier and the
    mod's cases and to no other task (merge-gate; the person's word of
    2026-12-18, "Agents shouldn't be running by hand. They need to be part of the merge sluice gate"; the user's of
    2026-12-03, "we do not want the slow tests running anywhere")."""
    root = pathlib.Path(__file__).resolve().parents[2]
    tasks = tasks_of()
    static = sorted(f"{project}:{name}" for project, named in tasks.items() for name, tags in named.items()
                    if "check-static" in tags)
    assert static == ["nix:format", "nix:lint", "nix:test", "nix:typecheck", "plugin:format", "plugin:lint",
                      "plugin:typecheck", "tests:t-release", "tests:t-specs", "tests:t-word"], \
        f"moon tags {static} check-static"
    fast = sorted(f"{project}:{name}" for project, named in tasks.items() for name, tags in named.items()
                  if "check-fast" in tags)
    assert fast == ["tests:logic", "tests:mod"], f"moon tags {fast} check-fast"
    policy = tomllib.loads((root / ".config" / "sluice.toml").read_text())
    required = {name: branch.get("required") for name, branch in policy["branches"].items()}
    assert required and all(r == ["#check-static", "#check-fast"] for r in required.values()), \
        f"crew's policy requires {required}"
