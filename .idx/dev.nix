# To learn more about how to use Nix to configure your environment
# see: https://developers.google.com/idx/guides/customize-idx-env
{ pkgs, ... }: {
  # Which nixpkgs channel to use.
  channel = "stable-24.05"; # or "unstable"
  # Use https://search.nixos.org/packages to find packages
  packages = [
    pkgs.python310
    pkgs.python310Packages.pip
    pkgs.nodejs_20
    pkgs.docker
    pkgs.docker-compose
    pkgs.cloudflared       # Essential for creating the secure dev tunnel
    pkgs.ffmpeg            # Local processing utilities
    pkgs.aria2             # Required for worker-video simulation
    pkgs.go
    pkgs.git
    pkgs.pkg-config        # Critical for Go crypto dependencies
    pkgs.openssl           # For encryption handshakes
    pkgs.openssh
    pkgs.sudo
    pkgs.sudo-rs
  ];

  # ENABLE DOCKER DAEMON IN IDX
  services.docker.enable = true;

  # Sets environment variables in the workspace
  env = {
    MODE = "DEV";
  };

  # IDX specific settings
  idx = {
    # Search for the extensions you want on https://open-vsx.org/ and use "publisher.id"
    extensions = [
      # "vscodevim.vim"
      "google.gemini-cli-vscode-ide-companion"
      "ms-python.python"
      "ms-azuretools.vscode-docker"
      "bradlc.vscode-tailwindcss"
      "golang.go"
      "ms-azuretools.vscode-containers"
      "ms-python.debugpy"
    ];

    # Enable previews and Docker support
    previews = {
      enable = true;
      previews = {
        web = {
          # Point the preview to our Gateway which is mapped to 8080
          # We use a dummy command because the server is already running in Docker
          command = ["tail" "-f" "/dev/null"]; 
          manager = "web";
          env = {
            # Environment variables to set for your server
            PORT = "8080";
          };
        };
      };
    };

    # Workspace lifecycle hooks
    workspace = {
      # Runs when a workspace is first created
      onCreate = {
        # Ensure folders exist and set local user permissions (no sudo needed)
        init-folders = "mkdir -p data/cache data/mongo data/redis data/sessions config/workers apps/manager apps/worker-video apps/worker-manga apps/web apps/gateway apps/stream-engine";
        set-permissions = "chmod -R 777 data/ apps/ config/";
      };
      # Runs when the workspace is (re)started
      onStart = {
        # The 'services.docker.enable' handles startup. We just ensure the socket is writable.
        # This is a pragmatic fix for many container permission hurdles (Hurdle #5, #14).
        docker-socket-permissions = "sudo chmod 666 /var/run/docker.sock || true";
      };
    };
  };
}
