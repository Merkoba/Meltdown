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
        pythonPackages = pkgs.python3Packages;

        # The 'tkinterdnd2' package (replaces the unmaintained universal fork)
        tkinterdnd2 = pythonPackages.buildPythonPackage rec {
          pname = "tkinterdnd2";
          version = "0.4.3";
          pyproject = true;

          build-system = [
            pythonPackages.setuptools
          ];

          src = pythonPackages.fetchPypi {
            inherit pname version;
            sha256 = "03a932a11b42ab139c4552b414aa10ee8a087b8386b52baca8c62939760c2ef2";
          };

          # The PyPI source contains pre-compiled 'libtkdnd' .so files.
          # We use autoPatchelfHook to link them correctly to NixOS's X11 and Tcl libraries.
          nativeBuildInputs = [
            pkgs.autoPatchelfHook
          ];

          buildInputs = [
            pkgs.libX11
            pkgs.libXcursor
            pkgs.stdenv.cc.cc.lib
            pkgs.tcl
            pkgs.tk
          ];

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
              (pkgs.python3.withPackages (ps: dependencies ++ [ ps.ruff ps.mypy ]))
              pkgs.pyright
            ];
            shellHook = ''
              export LD_LIBRARY_PATH=${pkgs.lib.makeLibraryPath [
                pkgs.stdenv.cc.cc.lib
                pkgs.libX11
                pkgs.tcl
                pkgs.tk
              ]}:$LD_LIBRARY_PATH
            '';
          };
        };
      }
    );
}
