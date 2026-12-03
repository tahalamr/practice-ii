# Practice II design

## Cleaning decision

When an ID occurs more than once, the program excludes every row with that ID and reports the affected records. The CSV does not identify which row is authoritative. The source remains available for the user to review and correct.

## Architecture choice

The existing command-line entry point still uses argparse. It reads options and prints messages. The new analysis module loads transactions, reuses the Practice I field validation and works with the resulting DataFrame. Keeping calculations in separate functions makes it possible to test totals and exports with small CSV examples.
