# Tasks.org isolated Nix package

This flake packages the official x86_64 Linux AppImage for Tasks.org with a Bubblewrap-based launcher that limits the application's access to the host filesystem. It is intended for Linux x86_64 systems using Nix flakes.

## Requirements

- Nix with flakes enabled.
- An x86_64 Linux graphical session with `XDG_RUNTIME_DIR` set and either `DISPLAY` (X11) or `WAYLAND_DISPLAY` (Wayland) available.

## Build and run

Build with:

```sh
nix build .
./result/bin/tasks-org
```

Or run it directly:

```sh
nix run .
```

The flake uses the NixOS 26.11 nixpkgs branch, pinned by `flake.lock`. The AppImage is downloaded from [Tasks.org](https://update.tasks.org/tasks-org-linux-x86_64.AppImage) and checked against a fixed SHA-256 hash. When the upstream file changes, update the hash in `default.nix` before building the new version.

## Isolation and data

The launcher gives Tasks.org a separate home directory backed by `~/.local/share/tasks-org-isolated`, uses a temporary `/tmp`, and runs it with separate process, IPC, and UTS namespaces and no capabilities. It exposes the display socket needed by the desktop session.

The application still has network access for sync and sign-in, and access to the display server. This is filesystem and process isolation, not a virtual machine or a network sandbox.

For GitHub sign-in, a small per-launch broker accepts only HTTPS requests to GitHub's OAuth authorization endpoint and opens them with the host's default browser. The broker socket is removed when the application exits.

## Licensing

The Nix packaging and broker code in this repository are licensed under GPL-3.0-only; see [LICENSE](LICENSE). The Tasks.org AppImage is a separate upstream work and remains under its own license. See the [Tasks.org source repository](https://github.com/tasks/tasks) for its source and license information.
