import re
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

PATTERN = re.compile(r"convert_model_path\(([^\)]*)\)", re.MULTILINE)


def match_to_file(match: str) -> str:
    return "/".join(
        match.strip()
        .removeprefix("std::vector")
        .removeprefix("{")
        .removesuffix("}")
        .replace('"', "")
        .split(", ")
    )


def get_test_model_deps(file: pathlib.Path) -> set[str]:
    text = file.read_text()
    deps = set()
    for match in PATTERN.findall(text):
        dep = match_to_file(match)
        if "/" in dep and '.' not in dep:
            deps.add(dep)
    return deps


if __name__ == "__main__":
    TODO = [HERE]
    while TODO:
        for file in TODO.pop().iterdir():
            if file.suffix == ".cpp":
                deps = get_test_model_deps(file)
                if deps:
                    exe = file.with_suffix("").relative_to(HERE.parent)
                    print(f'{exe}: | {" \\\n  ".join(deps)}')

            elif file.is_dir():
                TODO.append(file)
