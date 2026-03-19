{
  description = "QuantLiteLab -- functional portfolio risk metric analysis";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs =
    {
      self,
      nixpkgs,
      flake-utils,
    }:
    flake-utils.lib.eachDefaultSystem (
      system:
      let
        pkgs = nixpkgs.legacyPackages.${system};
      in
      {
        devShells.default = pkgs.mkShell {
          buildInputs = with pkgs; [
            python312
            uv
            just
          ];

          shellHook = ''
            echo "QuantLiteLab devshell active"
            echo "  python: $(python3 --version)"
            echo "  uv:     $(uv --version)"
            echo "  just:   $(just --version)"
          '';
        };
      }
    );
}
