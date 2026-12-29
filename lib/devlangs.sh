# lib/devlangs.sh: sourced by mkcd and mkupdate: the languages of -dev.
# stage-dist.sh in the tree has the same names (DEV).
DEVLANGS=gcc,rust,go,clang,ocaml,nim
# dev_all ARCH [PROFILE]: what -dev all means there: OCaml has no port for 386; nix's
# tree (the branch nix, on gcc) stages gcc, Rust and Go only
dev_all(){
	[ "$2" != nix ] || { echo gcc,rust,go; return; }
	case $1 in 386) echo ${DEVLANGS/,ocaml/} ;; *) echo $DEVLANGS ;; esac
}
# dev_check NAME LIST ARCH [PROFILE]: exits 2 for a language that is not there
dev_check(){
	local l
	for l in ${2//,/ }; do
		case ,$DEVLANGS, in *,$l,*) ;; *) echo "$1: -dev: no language $l (${DEVLANGS//,/, })" >&2; exit 2 ;; esac
		[ "$4" != nix ] || case $l in gcc|rust|go) ;; *) echo "$1: -dev $l: not for nix (its branch's stage-dist.sh has no $l yet)" >&2; exit 2 ;; esac
		[ "$l.$3" != ocaml.386 ] || { echo "$1: -dev ocaml: OCaml has no port for 386" >&2; exit 2; }
	done
}
