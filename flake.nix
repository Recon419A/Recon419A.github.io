{
  description = "Hunter's blog: Zola static site, built by Nix, served by GitHub Pages";

  # Channel tarball, not github: — only moves once Hydra has built the release, so zola is always cached.
  inputs.nixpkgs.url = "https://channels.nixos.org/nixos-unstable/nixexprs.tar.xz";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "aarch64-darwin" ];
      forAll = f: nixpkgs.lib.genAttrs systems (s: f nixpkgs.legacyPackages.${s});
    in {
      # `nix build` -> ./result is the finished site, exactly what Pages serves.
      packages = forAll (pkgs: {
        default = pkgs.stdenvNoCC.mkDerivation {
          name = "blog";
          src = self;
          nativeBuildInputs = [ pkgs.zola ];
          # zola builds an HTTP client at startup and panics without a CA bundle, even offline.
          SSL_CERT_FILE = "${pkgs.cacert}/etc/ssl/certs/ca-bundle.crt";
          buildPhase = "zola build --output-dir $out";
          dontInstall = true;
        };
      });

      # `nix develop -c zola serve` -> live preview at http://127.0.0.1:1111
      devShells = forAll (pkgs: { default = pkgs.mkShell { packages = [ pkgs.zola ]; }; });
    };
}
