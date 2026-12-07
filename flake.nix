{
  description = "A Nix flake to run and install Meltdown";
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };
  outputs = {self, nixpkgs, flake-utils}:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs {inherit system;};
        python = pkgs.python314;
        pythonPackages = python.pkgs;

        # The 'tkinterdnd2' package (replaces the unmaintained universal fork)
        tkinterdnd2 = pythonPackages.buildPythonPackage rec {
          pname = "tkinterdnd2";
          version = "0.7.0";
          pyproject = true;

          build-system = [
            pythonPackages.setuptools
          ];

          src = pythonPackages.fetchPypi {
            inherit pname version;
            sha256 = "bc5039c28092a702ee70fe15bd9b948cb579571e3b46ba4a092c9929966ca9f3";
          };

          # The PyPI source contains pre-compiled 'libtkdnd' .so files for Tcl 8 and Tcl 9.
          # We use autoPatchelfHook to link them correctly to NixOS's X11 and Tcl libraries.
          # Python 3.14's tkinter in nixpkgs uses Tcl/Tk 9, so the tcl9 build is the one loaded.
          nativeBuildInputs = [
            pkgs.autoPatchelfHook
          ];

          buildInputs = [
            pkgs.libX11
            pkgs.libXcursor
            pkgs.stdenv.cc.cc.lib
            pkgs.tcl-9_0
            pkgs.tk-9_0
          ];

          # The Tcl 8 builds are also shipped and can't find libtcl8 here, they are never loaded
          autoPatchelfIgnoreMissingDeps = true;
          doCheck = false;
        };

        # The 'q' package is missing from nixpkgs, so we build it inline from PyPI
        q-debug = pythonPackages.buildPythonPackage rec {
          pname = "q";
          version = "2.7";
          pyproject = true;
          build-system = [
            pythonPackages.setuptools
          ];
          src = pythonPackages.fetchPypi {
            inherit pname version;
            sha256 = "8e0b792f6658ab9e1133b5ea17af1b530530e60124cf9743bc0fa051b8c64f4e";
          };

          doCheck = false;
        };

        # Standard dependencies mapped directly from requirements.txt
        dependencies = [
          q-debug
          tkinterdnd2
        ] ++ (with pythonPackages; [
          psutil
          appdirs
          pygments
          pillow
          prompt-toolkit
          rich
          requests
          watchdog
          gitpython
          beautifulsoup4
          litellm
          tenacity
          tkinter
          pyspellchecker
          xlib
          pypdf
          markdown
          weasyprint
        ]);

        # Helper function to build the application
        mkMeltdown = {extraDeps ? [], isVulkan ? false}: pythonPackages.buildPythonApplication {
          pname = "meltdown";
          meta.license = pkgs.lib.licenses.gpl3Only;
          version = "805.0.0";
          pyproject = true;

          build-system = [
            pythonPackages.hatchling
          ];
          src = ./.;
          propagatedBuildInputs = dependencies ++ extraDeps;

          nativeBuildInputs = [ pkgs.jq ] ++ (
            if isVulkan then
              [ pkgs.makeWrapper ]
            else
              []
          );
          postInstall = ''
            PROGRAM_NAME=$(jq -r '.program' meltdown/manifest.json)
            TITLE=$(jq -r '.title' meltdown/manifest.json)

            mkdir -p $out/share/applications
            mkdir -p $out/share/icons/hicolor/512x512/apps

            cp $PROGRAM_NAME/icon.png $out/share/icons/hicolor/512x512/apps/$PROGRAM_NAME.png

            cat > $out/share/applications/$PROGRAM_NAME.desktop <<EOF
            [Desktop Entry]
            Version=1.0
            Name=$TITLE
            Exec=$out/bin/$PROGRAM_NAME
            Icon=$PROGRAM_NAME
            Terminal=false
            Type=Application
            Categories=Utility;
            EOF
          '' + (
            if isVulkan then
              ''
              # Inject Vulkan loader and rocm-smi paths into the executable
              wrapProgram $out/bin/$PROGRAM_NAME \
                --prefix LD_LIBRARY_PATH : "${pkgs.vulkan-loader}/lib" \
                --prefix PATH : "${pkgs.lib.makeBinPath [ pkgs.rocmPackages.rocm-smi ]}"
              ''
            else
              ""
          );
        };
      in {
        packages = {
          default = mkMeltdown {};
        };
        devShells = {
          default = pkgs.mkShell {
            buildInputs = [
              (python.withPackages (ps: dependencies ++ [ ps.ruff ps.mypy ]))
              pkgs.pyright
            ];
          };
        };
      }
    );
}
