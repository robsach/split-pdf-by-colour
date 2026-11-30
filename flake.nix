{
  description = "Python development shell";

  inputs = {
    nixpkgs.url = "https://channels.nixos.org/nixpkgs-unstable/nixexprs.tar.zst";
  };

  outputs = inputs: {
    devShells = builtins.mapAttrs (system: pkgs: {
      default = pkgs.mkShell {
        packages = [
          (pkgs.python3.withPackages (
            python-pkgs: with python-pkgs; [
              pypdf
              pillow
              numpy
            ]
          ))
          pkgs.poppler-utils
        ];
      };
    }) inputs.nixpkgs.legacyPackages;
  };
}
