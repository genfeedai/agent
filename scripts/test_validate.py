"""Regression checks for the manifest defects that prompted this release."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from validate import PLAYBOOKS, ROOT, validate
from build_submission import archive, skill_package_files
import zipfile


class PackageValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'package'
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns('.git', '.venv', 'build', '__pycache__', '.worktrees'))

    def change(self, name, update):
        path = self.root / name
        data = json.loads(path.read_text())
        update(data)
        path.write_text(json.dumps(data))

    def test_portable_unknown_field_rejected(self):
        self.change('plugin.json', lambda d: d.update(skills='./skills'))
        self.assertTrue(any('Additional properties' in e for e in validate(self.root)))

    def test_claude_component_conflict_rejected(self):
        self.change('.claude-plugin/marketplace.json', lambda d: d['plugins'][0].update(strict=False))
        self.change('plugins/claude/.claude-plugin/plugin.json', lambda d: d.update(skills='./skills'))
        self.assertTrue(any('conflicts' in e for e in validate(self.root)))

    def test_nested_version_drift_rejected(self):
        self.change('.grok-plugin/marketplace.json', lambda d: d['plugins'][0].update(version='0.0.0'))
        self.assertTrue(any('version' in e for e in validate(self.root)))

    def test_connector_drift_rejected(self):
        self.change('plugins/claude/.mcp.json', lambda d: d['mcpServers']['genfeed'].update(url='https://mcp.genfeed.ai/mcp'))
        self.assertIn('Claude connector URL drift', validate(self.root))

    def test_toolsets_query_rejected(self):
        old = 'https://mcp.genfeed.ai/mcp?toolsets=core,brand'
        self.change('mcp.json', lambda d: d['mcpServers']['genfeed'].update(url=old))
        self.assertIn('mcp.json: install URL must have no query; the server ignores it', validate(self.root))

    def test_toolsets_query_in_instructions_rejected(self):
        path = self.root / 'llms-install.md'
        path.write_text(path.read_text().replace('https://mcp.genfeed.ai/mcp`', 'https://mcp.genfeed.ai/mcp?toolsets=core`'))
        self.assertIn('llms-install.md: missing or stale install URL', validate(self.root))

    def test_antigravity_connector_drift_rejected(self):
        self.change('mcp_config.json', lambda d: d['mcpServers']['genfeed'].update(serverUrl='https://mcp.genfeed.ai/other'))
        self.assertIn('connector URL drift', validate(self.root))

    def test_writing_rule_missing_from_a_client_rejected(self):
        for name in ('GEMINI.md', 'rules/AGENTS.md', 'plugins/claude/skills/genfeed/SKILL.md'):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_text()
                path.write_text(original.replace('writingRules', 'rules'))
                self.assertIn(f'{name}: must tell the agent to read the brand writing rules before writing content', validate(self.root))
                path.write_text(original)

    def test_what_worked_missing_from_a_client_rejected(self):
        for name in ('skills/genfeed/SKILL.md', 'GEMINI.md', 'rules/AGENTS.md'):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_text()
                path.write_text(original.replace('get_insights(action=worked)', 'get_insights'))
                self.assertIn(f'{name}: must tell the agent to ask what worked before creating, in the shared words', validate(self.root))
                path.write_text(original)

    def test_brief_missing_from_a_client_rejected(self):
        for name in ('skills/genfeed/SKILL.md', 'GEMINI.md', 'rules/AGENTS.md'):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_text()
                path.write_text(original.replace('generate_media(action=brief)', 'generate_media'))
                self.assertIn(f'{name}: must tell the agent to show a brief before generating, in the shared words', validate(self.root))
                path.write_text(original)

    def test_claude_skill_null_metadata_rejected(self):
        path = self.root / 'plugins/claude/skills/genfeed/SKILL.md'
        path.write_text(path.read_text().replace('metadata:\n  version: "0.1.20"', 'metadata: null'))
        self.assertIn('Claude skill release version drift', validate(self.root))

    def test_claude_skill_version_drift_rejected(self):
        path = self.root / 'plugins/claude/skills/genfeed/SKILL.md'
        path.write_text(path.read_text().replace('0.1.20', '0.0.0'))
        self.assertIn('Claude skill release version drift', validate(self.root))

    def test_claude_skill_unknown_tool_rejected(self):
        path = self.root / 'plugins/claude/skills/genfeed/SKILL.md'
        path.write_text(path.read_text() + '\nCall `get_account_info`.\n')
        self.assertIn('plugins/claude/skills/genfeed/SKILL.md: unknown MCP tool get_account_info', validate(self.root))

    def test_claude_skill_symlink_rejected(self):
        path = self.root / 'plugins/claude/skills/genfeed/SKILL.md'
        path.unlink()
        path.symlink_to(self.root / 'skills/genfeed/SKILL.md')
        self.assertIn('Claude package must be self-contained', validate(self.root))

    def test_grok_native_connector_drift_rejected(self):
        self.change('.mcp.json', lambda d: d['mcpServers']['genfeed'].update(url='https://mcp.genfeed.ai/mcp/claude'))
        self.assertIn('connector URL drift', validate(self.root))

    def test_path_escape_rejected(self):
        self.change('.cursor-plugin/plugin.json', lambda d: d.update(skills='../outside'))
        self.assertTrue(any('invalid component path' in e for e in validate(self.root)))

    def test_credentials_redacted(self):
        secret = 'private-test-value'
        for extension in ('md', 'csv'):
            with self.subTest(extension=extension):
                path = self.root / f'bad.{extension}'
                path.write_text('https://example.com/?' + 'token=' + secret)
                errors = validate(self.root)
                self.assertTrue(any('credential-like' in e for e in errors))
                self.assertNotIn(secret, '\n'.join(errors))
                path.unlink()

    def test_nonportable_skill_metadata_rejected(self):
        path = self.root / 'skills/genfeed/SKILL.md'
        path.write_text(path.read_text().replace('metadata:\n', 'metadata:\n  nested: {value: bad}\n'))
        self.assertTrue(any('metadata must' in e for e in validate(self.root)))

    def test_empty_skill_frontmatter_rejected(self):
        path = self.root / 'skills/genfeed/SKILL.md'
        body = path.read_text().split('---', 2)[2]
        path.write_text('---\n---' + body)
        self.assertIn('SKILL.md: frontmatter must be a mapping', validate(self.root))

    def test_scalar_skill_metadata_rejected(self):
        path = self.root / 'skills/genfeed/SKILL.md'
        path.write_text(path.read_text().replace('metadata:\n  version: "0.1.20"', 'metadata: invalid'))
        self.assertIn('SKILL.md: metadata must map strings to strings', validate(self.root))

    def test_invalid_yaml_rejected(self):
        path = self.root / 'skills/genfeed/SKILL.md'
        path.write_text(path.read_text().replace('metadata:', 'metadata: [unterminated'))
        self.assertIn('SKILL.md: invalid YAML frontmatter', validate(self.root))

    def test_openai_final_limits_stricter_than_upload(self):
        for field, limit in (('displayName', 30), ('shortDescription', 30),
                             ('longDescription', 4000), ('developerName', 80)):
            with self.subTest(field=field):
                original = (self.root / 'plugin.json').read_text()
                self.change('plugin.json', lambda d: d['extensions']['com.openai']['interface'].update({field: 'x' * (limit + 1)}))
                self.assertIn(f'OpenAI final submission: {field} must be 1-{limit} characters', validate(self.root))
                (self.root / 'plugin.json').write_text(original)

    def test_openai_short_description_boundary(self):
        self.change('plugin.json', lambda d: d['extensions']['com.openai']['interface'].update(shortDescription='x' * 30))
        self.change('submissions/listing.json', lambda d: d.update(tagline='x' * 30))
        copy = self.root / 'submissions/form-copy.md'
        copy.write_text(copy.read_text().replace('| Short description | Create and schedule content |', '| Short description | ' + 'x' * 30 + ' |'))
        self.assertEqual([], validate(self.root))
        for description in ('First line\nSecond line', 'One line\n', 'One line\r'):
            self.change('plugin.json', lambda d: d['extensions']['com.openai']['interface'].update(shortDescription=description))
            self.assertIn('OpenAI final submission: shortDescription must be one line', validate(self.root))

    def test_submission_copy_drift_rejected(self):
        self.change('submissions/listing.json', lambda d: d.update(tagline='Different tagline'))
        errors = validate(self.root)
        self.assertIn('submission tagline differs from OpenAI short description', errors)
        self.assertIn('portal short description differs from listing', errors)

    def test_codex_interface_drift_rejected(self):
        self.change('.codex-plugin/plugin.json', lambda d: d['interface'].update(logo='./assets/logo.jpg'))
        errors = validate(self.root)
        self.assertIn('.codex-plugin/plugin.json: interface.logo differs from plugin.json', errors)
        self.assertIn('.codex-plugin/plugin.json: interface.logo must be a packaged PNG', errors)

    def test_missing_registry_icons_rejected(self):
        self.change('server.json', lambda d: d.pop('icons'))
        self.assertIn('server.json: MCP Registry icons are required', validate(self.root))

    def test_registry_version_follows_the_server_not_the_plugin(self):
        self.change('server.json', lambda d: d.update(version='0.3.10'))
        self.assertEqual([], validate(self.root))
        self.change('server.json', lambda d: d.update(version='0.3.10-icons.1'))
        self.assertIn('server.json: version must be a release semver', validate(self.root))

    def test_package_passes(self):
        self.assertEqual([], validate(self.root))

    def test_removed_tool_in_playbook_rejected(self):
        path = self.root / 'skills/genfeed/SKILL.md'
        path.write_text(path.read_text() + '\nCall `get_account_info`.\n')
        self.assertIn('skills/genfeed/SKILL.md: unknown MCP tool get_account_info', validate(self.root))

    def test_retired_tool_in_every_playbook_rejected(self):
        for filename in PLAYBOOKS:
            with self.subTest(filename=filename):
                path = self.root / filename
                original = path.read_text()
                path.write_text(original + '\nCall `create_post`.\n')
                self.assertIn(f'{filename}: unknown MCP tool create_post', validate(self.root))
                path.write_text(original)

    def test_playbook_files_exist(self):
        for filename in PLAYBOOKS:
            self.assertTrue((ROOT / filename).is_file(), filename)

    def test_gemini_unknown_tool_rejected(self):
        path = self.root / 'GEMINI.md'
        path.write_text(path.read_text() + '\nCall `unknown_tool_fixture`.\n')
        self.assertIn('GEMINI.md: unknown MCP tool unknown_tool_fixture', validate(self.root))

    def test_generated_tool_table_drift_rejected(self):
        path = self.root / 'skills/genfeed/references/tools.md'
        path.write_text(path.read_text().replace('`get_context`', '`get_account_info`'))
        self.assertIn('tool catalog: generated Markdown drift; rerun refresh_tools.py', validate(self.root))

    def test_missing_acceptance_tool_rejected(self):
        path = self.root / 'submissions/tool-acceptance.csv'
        lines = path.read_text().splitlines()
        path.write_text('\n'.join(lines[:-1]) + '\n')
        self.assertIn('tool catalog: acceptance inventory differs from snapshot', validate(self.root))

    def test_acceptance_approval_drift_rejected(self):
        path = self.root / 'submissions/tool-acceptance.csv'
        path.write_text(path.read_text().replace('get_context,core,no,', 'get_context,core,yes,'))
        self.assertIn('tool catalog: acceptance metadata drift for get_context', validate(self.root))


class SubmissionArchiveTests(unittest.TestCase):
    def test_skills_archive_has_plugin_root_assets_and_no_connection_config(self):
        files = [ROOT / name for name in ('plugin.json', 'LICENSE', 'mcp.json', '.mcp.json',
                 'skills/genfeed/SKILL.md', 'assets/icon-512.png')]
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'skills.zip'
            archive(target, skill_package_files(files))
            with zipfile.ZipFile(target) as package:
                self.assertEqual(set(package.namelist()), {
                    'plugin.json', 'LICENSE', 'skills/genfeed/SKILL.md', 'assets/icon-512.png'})
                manifest = json.loads(package.read('plugin.json'))
                self.assertEqual(manifest['name'], 'genfeed')
                self.assertIn(manifest['extensions']['com.openai']['interface']['logo'].removeprefix('./'), package.namelist())
