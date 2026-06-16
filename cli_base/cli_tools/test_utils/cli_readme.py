import textwrap
from pathlib import Path

from bx_py_utils.auto_doc import assert_readme_block
from bx_py_utils.path import assert_is_file

from cli_base.cli_tools.test_utils.rich_test_utils import BASE_WIDTH


def remove_until_usage(text: str, usage_prefix: str = 'usage: ') -> str:
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        if line.startswith(usage_prefix):
            return '\n'.join(lines[idx:])
    raise ValueError('No usage line found')


def wrap_text(text: str, width: int = BASE_WIDTH) -> str:
    """
    Wrap the text to the specified width, preserving existing line breaks.

    tyro doesn't add line breaks in DocStrings. This can be used to add them manually
    for better readability in the README.
    """
    wrapped_lines = []
    for line in text.splitlines():
        wrapped_lines.extend(textwrap.wrap(line, width=width) or [''])
    return '\n'.join(wrapped_lines)


def assert_cli_help_in_readme(
    *,
    readme_path: Path,
    text_block: str,
    marker: str,
    cli_epilog: str = '',
    usage_prefix: str | None = 'usage: ',
    wrap_width: int | None = BASE_WIDTH,
):
    assert_is_file(readme_path)

    if cli_epilog:
        text_block = text_block.replace(cli_epilog, '')

    if usage_prefix is not None:
        text_block = remove_until_usage(text_block, usage_prefix=usage_prefix)

    if wrap_width is not None:
        text_block = wrap_text(text_block, width=wrap_width)

    text_block = f'```\n{text_block.strip()}\n```'
    assert_readme_block(
        readme_path=readme_path,
        text_block=text_block,
        start_marker_line=f'[comment]: <> (✂✂✂ auto generated {marker} start ✂✂✂)',
        end_marker_line=f'[comment]: <> (✂✂✂ auto generated {marker} end ✂✂✂)',
    )
