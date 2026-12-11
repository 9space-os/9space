# Developing on 9space: acme, gopls and the keen agent

This page sets up 9space for writing software on 9space itself. acme is the
editor. gopls answers Go questions in it through acme-lsp, and keen is a
coding agent that works in an acme window. keen talks to a language model
over an OpenAI-compatible API, for example a llama.cpp server on another
machine. keen comes on the CD with `dist/bin/mkcd -keen` ([[Building]]).
gopls and acme-lsp are not on the CD: build them on Linux and copy them over.

What you need on 9space: Go (`/amd64/go`, on the `full` CD or with `-dev go`,
see [[Toolchains]]) and a network.

## Copying programs to 9space

On Linux, serve the directory with the programs:

```sh
cd ~/Devel/9space/tools/keen/out/amd64 && python3 -m http.server 18310
```

On 9space, fetch them into your `bin`, which is in your path:

```rc
mkdir -p $home/bin/amd64
for(p in keenfs Keen){hget http://LINUXHOST:18310/$p >$home/bin/amd64/$p; chmod +x $home/bin/amd64/$p}
```

## keen, the agent

keen (`tools/keen`, see its `PLAN9.md`) is the agent as a file server,
`keenfs`, on `/mnt/keen`, with the acme client `Keen`.

On a system installed from a CD made with `-keen`, keenfs and Keen are in
`/$objtype/bin`. Otherwise build them on Linux:

```sh
cd ~/Devel/9space/tools/keen && scripts/9space-build.sh    # out/amd64/keenfs, Keen
```

and copy both programs to 9space as described above. Then tell keen where the
model is, in `$home/.keen/configs.json` (the CD has an example:
`mkdir -p $home/.keen; cp /sys/lib/keen/configs.example.json $home/.keen/configs.json`,
then put in the server's address). For a llama.cpp server
(`llama-server --host 0.0.0.0 --port 8080 ...` with a model that does tool
calls) it looks like this:

```json
{
  "active_provider": "openai-compatible",
  "active_model": "qwen",
  "providers": {
    "openai-compatible": {
      "models": ["qwen"],
      "api_key": "none",
      "base_url": "http://LINUXHOST:8080/v1"
    }
  }
}
```

keen asks llama.cpp for its context size (`/props`). Other providers (Anthropic,
OpenAI, ...) are set up as in keen's `README.md`. Check that 9space reaches
the server with `hget http://LINUXHOST:8080/props`.

### In acme

In acme, open the directory of your project. Type `Keen` in its tag and click
it with the middle button. A window `/dir/+Keen.N` opens, and keenfs starts
when it is not already running.

- Type a prompt at the end of the window and press Enter to send it.
  `Send` sends text that has newlines of its own, such as pasted text.
- The conversation appears above the prompt. `>` marks your prompts, an
  indented line marks a tool call, and `?` marks a question.
- When the agent asks you something, the window shows `?`, the question and
  numbered options (the first is its recommendation). Type a number, or an
  answer of your own, or `cancel`, and press Enter.
- Before the agent writes or edits a file, or runs an rc command it does not
  know to be safe, it asks. The question shows the diff. Click `Allow`,
  `Session` (allow this tool for the rest of the session) or `Deny` in the
  tag.
- `Stop` ends the turn, `Clear` starts the conversation anew, and `Mode plan`
  (read only), `Mode build` or `Mode yolo` (no questions) set the mode.
  `Del` closes the session.
- File names in the output (`main.go:12`) open with the right button, as
  anywhere in acme.

The agent's `rc` tool runs each command in rc, with a note group and a name
space of its own and a timeout. A command that binds or mounts changes only
its own name space. A program it starts with `&` keeps running, as in any
rc.

### MCP servers

keen takes MCP servers' tools as in keen's `README.md`: the servers are in
`$home/.keen/mcp/configs.json` (or `keenfs -mcp-config FILE`). A server that
runs as a program on 9space is started by keenfs. For example, 9front-mcp
(on CDs made with `-mcp`) gives the agent its tools for another directory:

```json
{"servers": {"nine": {"command": "/amd64/bin/9front-mcp", "args": ["-stdio", "-dir", "/usr/glenda/src/other"]}}}
```

`cat /mnt/keen/ctl` lists the servers (`mcp nine connected tools 7`). The
agent asks before each call of a server's tool, as before a file is written.

### From rc

keenfs works without acme:

```rc
keenfs -d $home/src/proj &
n=`{cat /mnt/keen/new}
echo 'explain main.go in two sentences' >/mnt/keen/$n/prompt
cat /mnt/keen/$n/log                   # ends when the turn is done
echo allow >/mnt/keen/$n/ask           # a tool's request (? ... wants ...)
echo 2 >/mnt/keen/$n/ask               # the agent's question: an option's number, words, or cancel
cat /mnt/keen/$n/ctl
echo close >/mnt/keen/$n/ctl
```

keenfs mounts in the name space it starts in, and also posts itself in
`/srv/keen.$user.PID`. Another window mounts it with
`mount -c /srv/keen.$user.PID /mnt/keen`.

## gopls in acme (acme-lsp)

gopls and acme-lsp build for 9space unchanged:

```sh
GOPATH=$HOME/go-plan9 GOOS=plan9 GOARCH=amd64 ~/Devel/9space/toolchain/go/go/bin/go install \
	golang.org/x/tools/gopls@v0.24.0 9fans.net/acme-lsp/cmd/acme-lsp@v0.14.0 9fans.net/acme-lsp/cmd/L@v0.14.0
ls $HOME/go-plan9/bin/plan9_amd64       # gopls acme-lsp L: copy them to 9space
```

`L`, the command for acme's tag, talks to acme-lsp over TCP on the loopback
address. 9space, like 9front, has no loopback interface until you configure
one:

```rc
ip/ipconfig loopback /dev/null 127.1
```

`$home/lib/acme-lsp/config.toml`:

```toml
ProxyNetwork = "tcp"
ProxyAddress = "127.0.0.1:4389"
WorkspaceDirectories = ["/usr/glenda/src/proj"]
RootDirectory = "/usr/glenda/src/proj"

[Servers.gopls]
Command = ["/usr/glenda/bin/amd64/gopls"]

[[FilenameHandlers]]
Pattern = '\.go$'
LanguageID = "go"
ServerKey = "gopls"
```

gopls runs the `go` command, so `/amd64/go/bin` must be in the path
(`bind -a /amd64/go/bin /bin`, with `GOTOOLCHAIN=local`). acme makes its own
name space, so start acme-lsp from inside acme: type `acme-lsp &` in a tag and
click it with the middle button. Then, in a Go file, middle-click `L def`
(definition), `L hov` (hover), `L syms` (the file's symbols) or `L ws` (the
workspace directories). `L -h` lists the rest (`refs`, `rn`, `fmt`, `comp`,
...). The diagnostics appear in the window `/LSP/Diagnostics`.
