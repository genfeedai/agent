"""Offline package checks. Live client acceptance is a separate manual gate."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from jsonschema import FormatChecker, validators
import yaml
from refresh_tools import render_tools

ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = (
    'plugin.json', '.codex-plugin/plugin.json', 'mcp.json', '.mcp.json', 'plugins/claude/.mcp.json', 'server.json', 'gemini-extension.json',
    'plugins/claude/.claude-plugin/plugin.json', '.claude-plugin/marketplace.json',
    '.cursor-plugin/plugin.json', '.cursor-plugin/mcp.json',
    '.grok-plugin/plugin.json', '.grok-plugin/marketplace.json',
    '.agents/plugins/marketplace.json',
    '.antigravity-plugin/plugin.json', 'mcp_config.json',
)
URL_PATTERN = re.compile(r'https?://[^\s)\]>"\x27`]+')
CREDENTIAL_PATTERN = re.compile(
    r'gf_(?:live|test)_|(?:[?&#])(?:api[_-]?key|access[_-]?token|refresh[_-]?token|token|key|secret|password)=|://[^/\s:]+:[^/\s@]+@', re.I
)
# Hand-written files that tell an agent or a reviewer which tools to call. Every
# backticked snake_case name in them must be a tool in the catalog snapshot.
PLAYBOOKS = (
    'skills/genfeed/SKILL.md', 'plugins/claude/skills/genfeed/SKILL.md', 'plugins/claude/README.md',
    'GEMINI.md', 'rules/AGENTS.md', 'llms-install.md', 'README.md', 'AGENTS.md', 'CONTRIBUTING.md',
    'submissions/test-cases.md', 'submissions/reviewer-setup.md', 'submissions/demo-script.md',
)
# Backticked snake_case words in those files that are not tools: response states.
NOT_TOOLS = {'approval_pending'}
# Every client file that tells an agent how to write content must send it to the brand rules.
WRITING_RULE_FILES = (
    'skills/genfeed/SKILL.md', 'plugins/claude/skills/genfeed/SKILL.md', 'GEMINI.md', 'rules/AGENTS.md', 'README.md',
)
WRITING_RULE_MARKERS = ('action: brand_context', 'writingRules')
# The clients that can create media tell the agent to ask what worked first. This is the sentence the
# Genfeed MCP server instructions and Genfeed Desktop carry (WHAT_WORKED_AGENT_INSTRUCTION in genfeed.ai).
WHAT_WORKED_FILES = ('skills/genfeed/SKILL.md', 'GEMINI.md', 'rules/AGENTS.md')
WHAT_WORKED_INSTRUCTION = (
    'Before you create a video or image and the person has not named a reference, call get_insights(action=worked) '
    'with the format and show what it returns: their own best recent posts and the strongest outliers, each with its numbers. '
    'Let the person pick one as the reference. When it finds nothing, say so and offer to continue without a reference. '
    "Never copy a reference's footage or words."
)
# The same clients tell the agent to show a brief before it generates (BRIEF_AGENT_INSTRUCTION in genfeed.ai).
BRIEF_INSTRUCTION = (
    "Before generating a video or image, call generate_media(action=brief) with the hook, scenes with timing, length, format, reference if any, and the brand kit's requirements, and show the card. Generate nothing until the person presses Generate versions or Generate one. Then make each version with its own generate_media(action=media) call with briefId, call generate_media(action=versions) with the brief id and asset ids, and let the person pick one. For one result, make one. A video of more than one clip is a plan (plan_video, then start_video); a further clip with no approved plan is refused."
)
SKIP = {'.git', '.venv', '__pycache__', '.worktrees', 'build'}


def read_json(root, name):
    return json.loads((root / name).read_text())


def walk_values(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key, child
            yield from walk_values(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_values(child)


def validate_tool_catalog(root):
    errors = []
    try:
        catalog = read_json(root, 'skills/genfeed/references/tool-catalog.json')
        tools = catalog['tools']
        names = {tool['name'] for tool in tools}
        if len(names) != len(tools) or not re.fullmatch(r'[0-9a-f]{40}', catalog['sourceRevision']):
            errors.append('tool catalog: duplicate names or invalid source revision')
        if render_tools(catalog) != (root / 'skills/genfeed/references/tools.md').read_text():
            errors.append('tool catalog: generated Markdown drift; rerun refresh_tools.py')
        for filename in PLAYBOOKS:
            references = re.findall(r'`([a-z][a-z0-9]*_[a-z0-9_]+)`', (root / filename).read_text())
            for name in sorted(set(references) - names - NOT_TOOLS):
                errors.append(f'{filename}: unknown MCP tool {name}')
        with (root / 'submissions/tool-acceptance.csv').open(newline='') as file:
            rows = list(csv.DictReader(file))
        if len(rows) != len(tools) or {row['tool'] for row in rows} != names:
            errors.append('tool catalog: acceptance inventory differs from snapshot')
        by_name = {tool['name']: tool for tool in tools}
        for row in rows:
            tool = by_name.get(row['tool'])
            if tool and (row['catalog_toolset'] != tool['toolset'] or
                         row['catalog_approval'] != ('yes' if tool['mutationPolicy'] == 'approval-required' else 'no')):
                errors.append(f"tool catalog: acceptance metadata drift for {row['tool']}")
    except (OSError, ValueError, KeyError, TypeError):
        errors.append('tool catalog: invalid or missing snapshot/acceptance inventory')
    return errors


def validate(root=ROOT):
    errors = []
    docs = {}
    for name in MANIFESTS:
        try:
            docs[name] = read_json(root, name)
            if not isinstance(docs[name], dict):
                raise ValueError('must be an object')
        except (OSError, ValueError) as exc:
            errors.append(f'{name}: {exc}')
    if errors:
        return errors
    for source in read_json(root, 'schemas/sources.json'):
        path = root / 'schemas' / source['file']
        if hashlib.sha256(path.read_bytes()).hexdigest() != source['sha256']:
            errors.append(f'{path.name}: upstream schema digest changed')
    for filename, schema_file in (
        ('plugin.json', 'agent-plugin.schema.json'),
        ('mcp.json', 'agent-mcp.schema.json'),
        ('.cursor-plugin/plugin.json', 'cursor-plugin.schema.json'),
        ('server.json', 'mcp-server.schema.json'),
    ):
        schema = read_json(root, f'schemas/{schema_file}')
        cls = validators.validator_for(schema)
        cls.check_schema(schema)
        for error in cls(schema, format_checker=FormatChecker()).iter_errors(docs[filename]):
            errors.append(f'{filename}: {error.json_path}: {error.message}')
    version = docs['plugin.json']['version']
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        errors.append('plugin.json: version must be a release semver')
    registry_version = docs['server.json'].get('version', '')
    if not re.fullmatch(r'\d+\.\d+\.\d+', registry_version):
        errors.append('server.json: version must be a release semver')
    for filename, data in docs.items():
        if filename == 'server.json':
            continue
        for key, value in walk_values(data):
            if key == 'version' and value != version:
                errors.append(f'{filename}: version {value} differs from {version}')
    skill = root / 'skills/genfeed/SKILL.md'
    parts = skill.read_text().split('---', 2)
    try:
        front = yaml.safe_load(parts[1]) if len(parts) == 3 and not parts[0].strip() else {}
    except yaml.YAMLError:
        errors.append('SKILL.md: invalid YAML frontmatter')
        front = {}
    if not isinstance(front, dict):
        errors.append('SKILL.md: frontmatter must be a mapping')
        front = {}
    allowed_frontmatter = {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}
    if set(front) - allowed_frontmatter:
        errors.append('SKILL.md: unsupported portable frontmatter field')
    metadata = front.get('metadata', {})
    if not isinstance(metadata, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in metadata.items()):
        errors.append('SKILL.md: metadata must map strings to strings')
    if not isinstance(metadata, dict):
        metadata = {}
    if not isinstance(front.get('description'), str) or not 1 <= len(front['description']) <= 1024:
        errors.append('SKILL.md: description must be 1-1024 characters')
    if front.get('name') != 'genfeed' or not front.get('description'):
        errors.append('SKILL.md: name and description required')
    if str(metadata.get('version')) != version:
        errors.append('SKILL.md: metadata.version differs from release')
    expected_url = docs['mcp.json']['mcpServers']['genfeed']['url']
    parsed = urlsplit(expected_url)
    if parsed.scheme != 'https' or parsed.netloc != 'mcp.genfeed.ai' or parsed.path != '/mcp':
        errors.append('mcp.json: unexpected public MCP endpoint')
    if parsed.query != 'toolsets=core,scheduler,content,generation,analytics,brand,knowledge,onboarding':
        errors.append('mcp.json: distribution toolset profile changed')
    connectors = [
        docs['.mcp.json']['mcpServers']['genfeed'],
        docs['.cursor-plugin/mcp.json']['mcpServers']['genfeed'],
        docs['gemini-extension.json']['mcpServers']['genfeed'],
        docs['server.json']['remotes'][0],
    ]
    for entry in connectors:
        if entry.get('url', entry.get('httpUrl')) != expected_url:
            errors.append('connector URL drift')
    if docs['mcp_config.json']['mcpServers']['genfeed'].get('serverUrl') != expected_url:
        errors.append('connector URL drift')
    for filename in WRITING_RULE_FILES:
        text = (root / filename).read_text()
        if any(marker not in text for marker in WRITING_RULE_MARKERS):
            errors.append(f'{filename}: must tell the agent to read the brand writing rules before writing content')
    for filename in WHAT_WORKED_FILES:
        if WHAT_WORKED_INSTRUCTION not in (root / filename).read_text():
            errors.append(f'{filename}: must tell the agent to ask what worked before creating, in the shared words')
    for filename in WHAT_WORKED_FILES:
        if BRIEF_INSTRUCTION not in (root / filename).read_text():
            errors.append(f'{filename}: must tell the agent to show a brief before generating, in the shared words')
    logo = docs['.antigravity-plugin/plugin.json'].get('logo', '')
    if Path(logo).is_absolute() or '..' in Path(logo).parts or not (root / logo).is_file():
        errors.append('.antigravity-plugin/plugin.json: invalid logo path')
    if docs['plugins/claude/.mcp.json']['mcpServers']['genfeed'].get('url') != 'https://mcp.genfeed.ai/mcp/claude':
        errors.append('Claude connector URL drift')
    if docs['plugins/claude/.mcp.json']['mcpServers']['genfeed'].get('type') != 'http':
        errors.append('plugins/claude/.mcp.json: native remote transport must be http')
    claude = docs['plugins/claude/.claude-plugin/plugin.json']
    entry = docs['.claude-plugin/marketplace.json']['plugins'][0]
    components = {'skills', 'commands', 'agents', 'hooks', 'mcpServers'}
    if entry.get('strict') is False and components.intersection(claude):
        errors.append('Claude strict:false conflicts with plugin components')
    if components.intersection(entry):
        errors.append('Claude marketplace must not duplicate plugin components')
    if entry['source'] != './plugins/claude' or entry['name'] != 'genfeed':
        errors.append('Claude marketplace must point at this package')
    codex_manifest = docs['.codex-plugin/plugin.json']
    openai_interface = docs['plugin.json']['extensions']['com.openai']['interface']
    for field in ('logo', 'composerIcon'):
        icon = codex_manifest.get('interface', {}).get(field)
        if icon != openai_interface.get(field):
            errors.append(f'.codex-plugin/plugin.json: interface.{field} differs from plugin.json')
        if not isinstance(icon, str) or not icon.endswith('.png'):
            errors.append(f'.codex-plugin/plugin.json: interface.{field} must be a packaged PNG')
        elif (root / icon).exists() and (root / icon).read_bytes()[16:24] != (512).to_bytes(4, 'big') * 2:
            errors.append(f'.codex-plugin/plugin.json: interface.{field} must be 512x512')
    if not docs['server.json'].get('icons'):
        errors.append('server.json: MCP Registry icons are required')
    codex = docs['.agents/plugins/marketplace.json']['plugins'][0]
    if codex['source'] != {'source': 'local', 'path': './'}:
        errors.append('Codex marketplace source must point at the repository root')
    if codex['policy'] != {'installation': 'AVAILABLE', 'authentication': 'ON_INSTALL'}:
        errors.append('Codex marketplace must require install-time authentication')
    for filename, data in docs.items():
        for key, value in walk_values(data):
            if key in {'skills', 'mcpServers', 'logo', 'composerIcon', 'icon'}:
                paths = value if isinstance(value, list) else [value]
                for path in paths:
                    if not isinstance(path, str):
                        continue
                    component_root = root / 'plugins/claude' if filename.startswith('plugins/claude/') else root
                    target = (component_root / path).resolve()
                    if Path(path).is_absolute() or '..' in Path(path).parts or not target.is_relative_to(root.resolve()) or not target.exists():
                        errors.append(f'{filename}: invalid component path {path}')
    for filename in ['README.md', 'llms-install.md', 'skills/genfeed/SKILL.md', 'GEMINI.md', 'submissions/form-copy.md']:
        urls = [u for u in URL_PATTERN.findall((root / filename).read_text()) if u.startswith('https://mcp.genfeed.ai/mcp?')]
        if not urls or any(u != expected_url for u in urls):
            errors.append(f'{filename}: missing or stale install URL')
    for path in root.rglob('*'):
        relative = path.relative_to(root)
        if set(relative.parts) & SKIP or not path.is_file():
            continue
        if path.is_symlink():
            errors.append(f'{relative}: symlinks are not packaged')
            continue
        if path.suffix not in {'.json', '.md', '.yml', '.py', '.txt', '.csv'}:
            continue
        text = path.read_text()
        if any(CREDENTIAL_PATTERN.search(u) for u in URL_PATTERN.findall(text)):
            errors.append(f'{relative}: credential-like URL (value redacted)')
        if path.suffix == '.md':
            for link in re.findall(r'\]\(([^)]+)\)', text):
                if '://' in link or link.startswith(('mailto:', '#')):
                    continue
                target = (path.parent / link.split('#')[0]).resolve()
                if not target.is_relative_to(root.resolve()) or not target.exists():
                    errors.append(f'{relative}: broken local link {link}')
    claude_skill = root / 'plugins/claude/skills/genfeed/SKILL.md'
    claude_front = yaml.safe_load(claude_skill.read_text().split('---', 2)[1])
    if not isinstance(claude_front, dict) or not isinstance(claude_front.get('metadata'), dict) or claude_front['metadata'].get('version') != version:
        errors.append('Claude skill release version drift')
    if (root / 'plugins/claude/skills').is_symlink() or any(p.is_symlink() for p in (root / 'plugins/claude').rglob('*')):
        errors.append('Claude package must be self-contained')
    listing = read_json(root, 'submissions/listing.json')
    if len(listing['tagline']) > 55 or len(listing['description']) > 2000:
        errors.append('listing copy exceeds Claude limits')
    interface = docs['plugin.json']['extensions']['com.openai']['interface']
    # Final directory limits are stricter than the portable package schema.
    # https://developers.openai.com/plugins/deploy/submission-errors
    for field, limit in (('displayName', 30), ('shortDescription', 30),
                         ('longDescription', 4000), ('developerName', 80)):
        value = interface.get(field)
        if not isinstance(value, str) or not value.strip() or len(value) > limit:
            errors.append(f'OpenAI final submission: {field} must be 1-{limit} characters')
        elif field != 'longDescription' and ('\n' in value or '\r' in value):
            errors.append(f'OpenAI final submission: {field} must be one line')
    if f"| Short description | {listing['tagline']} |" not in (root / 'submissions/form-copy.md').read_text():
        errors.append('portal short description differs from listing')
    if listing['tagline'] != interface.get('shortDescription'):
        errors.append('submission tagline differs from OpenAI short description')
    if docs['plugin.json']['author']['name'] != listing['publisherLegalName'] or interface['developerName'] != listing['publisherLegalName']:
        errors.append('publisher identity differs across manifest and listing')
    if listing['mcpUrl'] != expected_url:
        errors.append('submission listing URL drift')
    errors.extend(validate_tool_catalog(root))
    return errors


if __name__ == '__main__':
    failures = validate()
    for failure in failures:
        print(f'ERROR: {failure}', file=sys.stderr)
    if failures:
        sys.exit(1)
    print('PASS: official schemas, versions, discovery paths, URLs, skills and submission links')
