{pkgs ? import <nixpkgs> {}}:

let
  pythonEnv = pkgs.python3.withPackages (ps: [
    ps.pillow
  ]);
in pkgs.mkShell {
  packages = [
    pythonEnv
  ];

  shellHook = ''
    echo "mpv visual delta environment ready."
  '';
}