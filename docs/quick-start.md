# Quick start

Install the offline wheel in an isolated environment or run these commands from the source checkout.

```text
python -m zelio release doctor
python -m zelio release workflow examples/traffic-light/engineering.json
python -m zelio release capabilities hardware SR3B261BD
python -m zelio hardware recommend --digital-inputs 1 --digital-outputs 6
python -m zelio release workflow fbd-examples/boolean/project.json
```

Use --configuration to bind an existing project to a checked expansion and I/O allocation. The analog examples use --samples. Add --formal to require a successful Lean verification stage where available. Add --output report.json to create an auditable report in a new file. [Installation](installation.md) · [CLI reference](cli.md)
