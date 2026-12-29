"""bin/parts.py: 9space's parts, from paths.env and manifest.json (for
bin/status, pin, push, repos, fetch, cacert).

manifest.json: {"name", "parts": {part: {"path": a paths.env variable or
a path below it ("RUST_DIR/rust"), "branch", "commit"}}}.  A part is a git
repository, a worktree of one, or (BRANCHES) a branch of the tree that has no
worktree: its ref in the tree."""
import fnmatch, json, os, re, subprocess

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = os.path.dirname(HERE)
MANIFEST = os.path.join(HERE, 'manifest.json')

# the parts and where they are (a paths.env variable, then a path below it)
PARTS = [
	('tree', 'TREE'), ('tree-gcc', 'TREE_GCC'), ('tree-nix', 'TREE_NIX'),
	('tree-riscv', 'TREE_RISCV'), ('tree-upstream', 'TREE_UPSTREAM'),
	('gcc', 'GCC_DIR'),
	('rust', 'RUST_DIR'), ('rust/rust', 'RUST_DIR/rust'), ('rust/libc', 'RUST_DIR/libc'),
	('go', 'GO_DIR'), ('go/go', 'GO_DIR/go'),
	('clang', 'CLANG_DIR'),
	('ocaml', 'OCAML_DIR'), ('ocaml/ocaml', 'OCAML_DIR/ocaml'),
	('nim', 'NIM_DIR'), ('nim/nim', 'NIM_DIR/nim'),
	('python', 'PYTHON_DIR'), ('python/python', 'PYTHON_DIR/python'), ('python/openssl', 'PYTHON_DIR/openssl'),
	('mcp', 'MCP_DIR'), ('keen', 'KEEN_DIR'),
	('browser', 'BROWSER_DIR'), ('browser/servo', 'BROWSER_DIR/servo'), ('browser/mozjs', 'BROWSER_DIR/mozjs'),
	('plan9port', 'PLAN9PORT'),
	('dist', 'DIST'),
]

def env():
	"""paths.env's variables as absolute paths: the environment first, then
	local.env (one checkout's own settings, not in git), then paths.env"""
	vals = {'DIST': HERE}
	for name in ('paths.env', 'local.env'):	# local.env's override paths.env's
		p = os.path.join(HERE, name)
		if not os.path.isfile(p):
			continue
		for line in open(p):
			line = line.strip()
			if line and not line.startswith('#') and '=' in line:
				k, v = line.split('=', 1)
				vals[k] = absolute(v)
	for k in list(vals):
		if os.environ.get(k):
			vals[k] = os.environ[k]
	return vals

def absolute(v):
	"""a value of paths.env or local.env: absolute, ~/... or relative to the umbrella"""
	if v.startswith('~/'):
		return os.path.join(os.path.expanduser('~'), v[2:])
	return v if v.startswith('/') else os.path.join(TOP, v)

def where(spec, vals=None):
	vals = vals or env()
	var, _, rest = spec.partition('/')
	return os.path.join(vals[var], rest) if rest else vals[var]

def git(d, *args):
	# a source archive made a repository keeps its git data beside it (toolchain/rust:
	# rust.git for rust/, core.worktree=../rust): Rust's bootstrap wants no rust/.git
	gd = d.rstrip('/') + '.git'
	if not os.path.exists(os.path.join(d, '.git')) and os.path.isdir(gd):
		cmd = ['git', '--git-dir=' + gd]
	else:
		cmd = ['git', '-C', d]
	r = subprocess.run(cmd + list(args), capture_output=True, text=True, cwd=d if os.path.isdir(d) else None)
	return r.stdout.strip() if r.returncode == 0 else None

# the tree's other branches: worktrees only when one works on them (dist/bin/repos
# --worktrees); without its worktree a branch is the tree repository's ref
BRANCHES = {'tree-gcc': 'gcc', 'tree-nix': 'nix', 'tree-riscv': 'riscv', 'tree-upstream': 'upstream'}

def state(d, name=None, vals=None):
	"""branch, commit, number of changed tracked files, the directory and revision to ask
	git about (gitdir, head); None if no repository there. A branch of the tree without its
	worktree (name in BRANCHES): its ref in the tree's repository, 'worktree': False"""
	if not os.path.isdir(d) or git(d, 'rev-parse', '--git-dir') is None:
		if name in BRANCHES:
			tree = where('TREE', vals)
			b = BRANCHES[name]
			commit = git(tree, 'rev-parse', '--verify', '-q', 'refs/heads/' + b) if os.path.isdir(tree) else None
			if commit:
				return {'branch': b, 'commit': commit, 'dirty': 0, 'gitdir': tree, 'head': b, 'worktree': False}
		return None
	commit = git(d, 'rev-parse', 'HEAD')
	branch = git(d, 'rev-parse', '--abbrev-ref', 'HEAD')
	# the tracked files that differ from the commit, staged or not (paths from the top)
	changed = (git(d, 'diff', '--name-only', 'HEAD') or '').splitlines()
	expected = [f for f in changed if isexpected(name, d, f)]
	return {'branch': branch, 'commit': commit, 'dirty': len(changed) - len(expected), 'expected': len(expected),
		'gitdir': d, 'head': 'HEAD', 'worktree': True}

EXPECTED = os.path.join(HERE, 'expected-changes')

def expectations():
	"""expected-changes: [(part, glob, check)]"""
	out = []
	try:
		for line in open(EXPECTED):
			w = line.split('#', 1)[0].split()
			if len(w) >= 2:
				out.append((w[0], w[1], w[2] if len(w) > 2 else None))
	except OSError:
		pass
	return out

def isexpected(name, d, path):
	for part, glob, check in expectations():
		if part != name or not fnmatch.fnmatchcase(path, glob):
			continue
		if check is None:
			return True
		if check == 'install-path':
			# the commit's file with /usr/local/plan9 as the part's directory
			gd = d.rstrip('/') + '.git'
			cmd = ['git', '--git-dir=' + gd] if not os.path.exists(os.path.join(d, '.git')) and os.path.isdir(gd) else ['git', '-C', d]
			r = subprocess.run(cmd + ['show', 'HEAD:' + path], capture_output=True)
			try:
				now = open(os.path.join(d, path), 'rb').read()
			except OSError:
				return False
			# as lib/moveplan9.sh's sam command: ,s;/usr/local/plan9($|/|});NEW\1;g
			new = os.fsencode(d.rstrip('/')).replace(b'\\', b'\\\\')
			want = re.sub(rb'/usr/local/plan9($|/|\})', new + rb'\1', r.stdout, flags=re.M)
			return r.returncode == 0 and want == now
	return False

def load():
	try:
		return json.load(open(MANIFEST))
	except OSError:
		return {'name': '9space', 'parts': {}}
