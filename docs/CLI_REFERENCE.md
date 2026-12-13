# Command-Line Interface (CLI) Reference

Penstock provides both a native C executable (`bin/penstock`) and an interactive Python terminal interface (`python/penstock/cli.py`).

## Commands

### `demo`
Run pre-configured hydraulic demonstrations:

    # Compare both illustrative pressure traces
    python3 python/penstock/cli.py demo --scenario water-hammer

    # Show only one of the water hammer traces
    python3 python/penstock/cli.py demo --scenario water-hammer --surge-protection
    python3 python/penstock/cli.py demo --scenario water-hammer --no-surge-protection

    # Acoustic DMA leak localization
    python3 python/penstock/cli.py demo --scenario dma-leak

### `solve`
Steady-state solving is not implemented in the Python CLI. The command returns exit status 2 with an explanation rather than reporting success without solving the network.
