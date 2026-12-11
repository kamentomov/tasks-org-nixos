{
  description = "Isolated Tasks.org desktop application";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
      package = import ./default.nix { inherit pkgs; };
    in {
      packages.${system} = {
        default = package;
        tasks-org = package;
      };

      apps.${system}.default = {
        type = "app";
        program = "${package}/bin/tasks-org";
        meta.description = "Run Tasks.org in an isolated Bubblewrap environment.";
      };
    };
}
