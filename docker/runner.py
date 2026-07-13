"""
Optional: run scanners inside Docker containers instead of locally installed
binaries. Not required for the prototype — local subprocess calls in
scanners/*.py work fine for trusted projects on your own machine.

This becomes important once you're auditing untrusted third-party code,
since it keeps arbitrary project code from touching your host directly.

Example of how you'd containerize Semgrep instead of calling it locally:

    docker run --rm -v {target_dir}:/src semgrep/semgrep semgrep --config=auto --json /src

Left as a stub for now — wire this in once the core pipeline is validated.
"""

def run_in_docker(image: str, command: list[str], volume_map: dict[str, str]) -> str:
    import subprocess
    volumes = []
    for host_path, container_path in volume_map.items():
        volumes += ["-v", f"{host_path}:{container_path}"]
    full_cmd = ["docker", "run", "--rm", *volumes, image, *command]
    result = subprocess.run(full_cmd, capture_output=True, text=True)
    return result.stdout
