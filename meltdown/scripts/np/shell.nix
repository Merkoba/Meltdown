{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  buildInputs = with pkgs; [
    pkg-config
    gobject-introspection
    gtk3
    (python3.withPackages (ps: with ps; [
      dbus-python
    ]))
  ];
}
