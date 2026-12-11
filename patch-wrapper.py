import re, sys
from pathlib import Path
src, dst, opener, broker, core = sys.argv[1:]
s = Path(src).read_text()
def replace(old,new):
 global s
 if s.count(old)!=1: raise ValueError('Unexpected wrapper: '+old)
 s=s.replace(old,new)
root = re.search(r'/nix/store/[^/\s]+-fhsenv-rootfs',s).group()
start=s.index('# propagate /etc')
end=s.index('declare -a x11_args',start)
s=s[:start]+'''for i in hosts resolv.conf nsswitch.conf localtime fonts ssl/certs; do
  ro_mounts+=(--ro-bind-try "/etc/$i" "/etc/$i")
done
umask 077
mkdir -p "$HOME/.local/share/tasks-org-isolated"
chmod 700 "$HOME/.local/share/tasks-org-isolated"
# Private broker socket, unique per invocation.
broker_dir=$(mktemp -d "$XDG_RUNTIME_DIR/tasks-org.XXXXXXXX") || exit 1
BROKER "$broker_dir/socket" &
broker_pid=$!
trap 'kill "$broker_pid" 2>/dev/null || true; rm -rf "$broker_dir"' EXIT
for ((i=0;i<100;i++)); do
  [[ -S "$broker_dir/socket" ]] && break
  sleep 0.05
done
[[ -S "$broker_dir/socket" ]] || exit 1
auto_mounts=(
  --bind "$HOME/.local/share/tasks-org-isolated" "$HOME"
  --tmpfs /tmp
  --dir "$XDG_RUNTIME_DIR"
  --ro-bind "$broker_dir/socket" "$XDG_RUNTIME_DIR/tasks-org-browser.sock"
)
if [[ -n ${WAYLAND_DISPLAY:-} ]]; then
  auto_mounts+=(--ro-bind "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY" "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY")
fi
xauthority_args=()
if [[ -n ${XAUTHORITY:-} && -f $XAUTHORITY ]]; then
  xauthority_args+=(--ro-bind "$XAUTHORITY" "$XAUTHORITY")
fi
'''.replace('BROKER',broker)+s[end:]
replace('--dev-bind /dev /dev','--dev /dev\n--unshare-pid\n--unshare-ipc\n--unshare-uts\n--cap-drop ALL')
replace('--chdir "$(pwd)"','--chdir "$HOME"')
replace('--bind /nix /nix','--ro-bind /nix/store /nix/store\n--setenv SKIKO_RENDER_API SOFTWARE\n--setenv JAVA_TOOL_OPTIONS "-Djava.awt.headless=false"')
replace('"${x11_args[@]}"','"${x11_args[@]}" "${xauthority_args[@]}"\n--ro-bind '+opener+' "$(readlink -f '+root+'/usr/bin/xdg-open)"')
replace('exec "${cmd[@]}"','"${cmd[@]}"')
s = s.replace("mkdir -p", core + "/mkdir -p").replace("chmod 700", core + "/chmod 700").replace("$(mktemp", "$(" + core + "/mktemp").replace("rm -rf", core + "/rm -rf").replace("sleep 0.05", core + "/sleep 0.05").replace("$(readlink -f", "$(" + core + "/readlink -f")
Path(dst).write_text(s)
