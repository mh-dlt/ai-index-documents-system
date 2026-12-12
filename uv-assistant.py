import importlib.util
import json
import os
import re
import shutil
import subprocess
from collections.abc import Iterable
from pathlib import Path

# Python 3.11+ has tomllib in stdlib. For 3.10- fallback to 'tomli' if installed.
try:
    import tomllib  # type: ignore[attr-defined]
except ModuleNotFoundError:  # pragma: no cover
    try:
        import tomli as tomllib  # type: ignore
    except ModuleNotFoundError:
        tomllib = None  # we'll guard its usage

exclusive_packages = {
    "fastapi",
    "pydantic",
    "pymongo",
    "motor",
}

mirror = [
    # "--index",
    # "https://mirror-pypi.runflare.com/simple",
    # "https://package-mirror.liara.ir/repository/pypi",
    # "https://repo.hmirror.ir/python/simple",
]

base_env = {
    "UV_MANAGED": "false",
    "UV_NO_SYNC_VENV": "true",
    "PYTHONUTF8": "1",
}


def run_cmd(
    cmd: list[str],
    cwd: Path | None = None,
    return_result: bool = False,
) -> str:

    env = os.environ.copy()
    env.update(base_env)

    print()
    print(" ".join(cmd))
    print()

    if return_result:
        proc = subprocess.Popen(
            cmd,
            cwd=str(cwd) if cwd else None,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        result, err = proc.communicate()

        if err:
            print(err.strip())

        return result
    else:
        subprocess.run(
            cmd,
            check=False,
            cwd=str(cwd) if cwd else None,
            env=env,
        )


def name_only(
    name: str,
) -> str:

    name = name.strip()
    name = re.split(r";", name, maxsplit=1)[0]
    name = re.split(r"\[", name, maxsplit=1)[0]
    name = re.split(r"[<>=!~ ]", name, maxsplit=1)[0]
    result = name.replace("_", "-").lower()

    return result


def parse_pyproject_dependencies(
    pyproject_path: Path,
) -> set[str]:

    if not pyproject_path.exists():
        return set()
    if tomllib is None:
        return set()

    data = tomllib.loads(
        pyproject_path.read_text(encoding="utf-8")
    )
    deps = [
        d.strip()
        for d in data.get("project", {}).get(
            "dependencies", []
        )
    ]
    return {name_only(d) for d in deps}


def parse_requirements_names(
    req_path: Path,
) -> set[str]:

    if not req_path.exists():
        return set()
    names: set[str] = set()
    for line in req_path.read_text(
        encoding="utf-8"
    ).splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "-r ")):
            continue
        names.add(name_only(line))
    return names


def discover_dirs(
    root: Path,
) -> Iterable[Path]:

    yield root

    for child in root.iterdir():
        if (
            child.is_dir()
            and (child / "src").is_dir()
            and not (child / "index.html").exists()
        ):
            yield child


def ensure_uv_available() -> None:
    if shutil.which("uv") is None:
        raise RuntimeError("Uv is not installed.")


def ensure_venv_available(
    dir: Path,
) -> None:

    venv = dir / ".venv"

    if venv.exists():
        print("venv exists, Run 'uv sync'")
        run_cmd(
            [
                "uv",
                "sync",
                "--active",
                *mirror,
            ],
        )
    else:
        print("venv not exists, Run 'uv venv'")
        run_cmd(
            cmd=["uv", "venv"],
            cwd=dir,
        )
        ensure_venv_available(dir)


def ensure_pyproject(
    dir: Path,
) -> None:

    run_cmd(
        cmd=[
            "uv",
            "init",
            "--bare",
        ],
        cwd=dir,
    )


def check_requirements(
    dir: Path,
):
    installed = (
        importlib.util.find_spec("pipdeptree") is not None
    )
    ensure_pyproject(dir)
    if not installed:
        print(
            "pipdeptree is not installed, Installing pipdeptree..."
        )
        run_cmd(
            cmd=[
                "uv",
                "add",
                "pipdeptree",
                "--active",
                *mirror,
            ],
            cwd=dir,
        )


def get_top_packages(dir: Path):

    result = run_cmd(
        cmd=[
            "uv",
            "run",
            "pipdeptree",
            "--json",
        ],
        cwd=dir,
        return_result=True,
    )
    
    data: list[dict] = json.loads(result)

    root_pkgs = {}
    deps = set()
    for pkg in data:
        root_pkgs[pkg["package"]["package_name"]] = pkg[
            "package"
        ]["installed_version"]
        for dep in pkg.get("dependencies", []):
            deps.add(dep["package_name"])

    for name in deps:
        if (
            name in root_pkgs
            and not name in exclusive_packages
        ):
            root_pkgs.pop(name)

    return root_pkgs


def process(
    dir: Path,
    cwd: Path,
) -> None:

    pyproject = dir / "pyproject.toml"
    requirements = dir / "requirements.txt"

    ensure_pyproject(dir)

    root_pkgs = get_top_packages(cwd)

    requirements.write_text(
        "\n".join(
            f"{k}>={v}" for k, v in root_pkgs.items()
        ),
        encoding="utf-8",
    )

    deps_set = parse_pyproject_dependencies(pyproject)
    req_names = parse_requirements_names(requirements)
    to_remove = [i for i in deps_set if i not in req_names]

    if to_remove:
        print(
            f"Pruning from pyproject.toml: {' '.join(to_remove)}"
        )
        run_cmd(
            cmd=[
                "uv",
                "remove",
                *to_remove,
                "--active",
            ],
            cwd=dir,
        )
    else:
        print("No package to prune from pyproject.toml.")

    run_cmd(
        cmd=[
            "uv",
            "add",
            "-r",
            "requirements.txt",
            "--active",
            # "--no-sync",
            "--frozen",
            *mirror,
        ],
        cwd=dir,
    )

    print(f"Process done in {dir.name}")


def remove_uv_lock(
    dir: Path,
) -> None:
    uv_lock = dir / "uv.lock"

    if uv_lock.exists():
        try:
            uv_lock.unlink()
        except OSError:
            # If file is locked
            uv_lock.chmod(0o666)
            uv_lock.unlink(missing_ok=True)

    print(f"uv.lock removed in {dir.name}")


def main() -> None:

    cwd = Path.cwd()
    paths_list = list(discover_dirs(cwd))

    ensure_uv_available()
    ensure_venv_available(cwd)
    check_requirements(cwd)

    if not paths_list:
        return

    for path in paths_list:
        print(path)
        try:
            process(path, cwd)
            remove_uv_lock(path)
        except:
            pass
        print()

    for path in paths_list:
        for pycache_dir in path.rglob("__pycache__"):
            if pycache_dir.is_dir():
                shutil.rmtree(pycache_dir)

    remove_uv_lock(Path.cwd())


if __name__ == "__main__":
    main()
