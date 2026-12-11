{ pkgs ? import <nixpkgs> {} }:
let
  opener = pkgs.writeShellScript "tasks-url-request" ''
    umask 077
    printf '%s\n' "$1" | ${pkgs.socat}/bin/socat - UNIX-CONNECT:"$XDG_RUNTIME_DIR/tasks-org-browser.sock"
  '';
  app = pkgs.appimageTools.wrapType2 {
    pname = "tasks-org";
    version = "local";
    src = pkgs.fetchurl {
      url = "https://update.tasks.org/tasks-org-linux-x86_64.AppImage";
      hash = "sha256-Q77SHG1V7/TLCvhtvLABFd0hvQInC9TQtaLfIf0bgM0=";
    };
    extraPkgs = p: with p; [ libX11 libXext libXi libXrender libXtst libXrandr fontconfig freetype ];
  };
  broker = pkgs.writeShellScript "tasks-browser-broker" ''
    exec ${pkgs.python3}/bin/python3 ${./browser-broker.py} ${pkgs.xdg-utils}/bin/xdg-open "$@"
  '';
in pkgs.runCommand "tasks-org-isolated" { nativeBuildInputs = [ pkgs.python3 ]; } ''
  mkdir -p $out/bin $out/share/applications
  python3 ${./patch-wrapper.py} ${app}/bin/tasks-org $out/bin/tasks-org ${opener} ${broker} ${pkgs.coreutils}/bin
  chmod +x $out/bin/tasks-org
  cat > $out/share/applications/tasks-org.desktop <<DESKTOP
  [Desktop Entry]
  Name=Tasks.org
  Exec=tasks-org
  Type=Application
  Terminal=false
  Icon=tasks
  Categories=Office;
  DESKTOP
''
