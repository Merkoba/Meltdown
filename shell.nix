{ pkgs ? import <nixpkgs> {} }:
let
  pythonEnv = pkgs.python3.withPackages (ps: [
    ps.tkinter
    ps.psutil
  ]);
in pkgs.mkShell {
  packages = [
    pythonEnv
  ];

  # This exposes standard C/C++ libraries to dynamically linked pip wheels
  LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath [
    pkgs.stdenv.cc.cc.lib
    pkgs.zlib
    pkgs.glib
  ];
}