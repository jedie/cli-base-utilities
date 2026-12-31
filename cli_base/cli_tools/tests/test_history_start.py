from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from cli_base.cli_tools.git import Git
from cli_base.cli_tools.git_history import update_readme_history


class HistoryStartTest(TestCase):
    def test_fork_history(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            git = Git(cwd=root, detect_root=False)
            git.init(verbose=False)
            git.git_verbose_check_call('remote', 'add', 'origin', 'https://github.com/example/project.git')
            for message, tag in [('Upstream', 'v0.1'), ('Fork', None), ('Release', 'v0.2')]:
                git.git_verbose_check_call('commit', '--allow-empty', '-m', message)
                if tag:
                    git.git_verbose_check_call('tag', tag)
                else:
                    first = git.get_current_hash(verbose=False)

            # An upstream branch forked before our starting point and merged after the release.
            git.git_verbose_check_call('checkout', '-b', 'upstream', 'v0.1')
            git.git_verbose_check_call('commit', '--allow-empty', '-m', 'Unrelated upstream change')
            git.git_verbose_check_call('checkout', 'main')
            git.git_verbose_check_call('merge', '--no-edit', 'upstream')

            config = root / 'pyproject.toml'
            config.write_text(f'[tool.cli_base]\nversion_module_name = "cli_base"\nfirst_commit = "{first}"\n')
            readme = root / 'README.md'
            readme.write_text(
                '[comment]: <> (✂✂✂ auto generated history start ✂✂✂)\n'
                '[comment]: <> (✂✂✂ auto generated history end ✂✂✂)\n',
                encoding='utf-8',
            )
            update_readme_history(base_path=root)
            history = readme.read_text(encoding='utf-8')
            self.assertIn(' - Release', history)
            self.assertIn(' - Fork', history)
            self.assertNotIn('Upstream', history)
            self.assertNotIn('v0.1', history)
            self.assertNotIn('Unrelated upstream change', history)
            self.assertIn(f'{first}...v0.2', history)

            with self.assertRaises(ValueError):
                git.get_tag_history(first_commit_hash='--all')

            git.git_verbose_check_call('tag', 'deadbeef', 'v0.1')
            with self.assertRaises(ValueError):
                git.get_tag_history(first_commit_hash='deadbeef')

            config.write_text('[tool.cli_base]\nversion_module_name = "cli_base"\n')
            update_readme_history(base_path=root)
            self.assertIn(' - Upstream', readme.read_text(encoding='utf-8'))
