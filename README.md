<!-- Generated from private documentation source. Do not edit directly. Source SHA256: 0c297c64a4242e415acf989b34d64969a94a5f8194bf96eba0764b4e06cefbfe -->

# termcade games

Asteroid, Tetris and Brickough are WebAssembly games for [termcade](https://github.com/aviorstudio/termcade).

```sh
termcade add aviorstudio/asteroid
termcade add aviorstudio/tetris
termcade add aviorstudio/brickough
```

Each game is implemented in Rust and exports Termcade’s WebAssembly ABI through `termcade-sdk`. The games keep their existing directories, `termcade.toml` manifests and independent `build/` outputs. Run an installed package through a caller-owned Termcade session.

The Cargo workspace locks the SDK to an exact Git revision. Rust 1.94 builds `wasm32-wasip1` reactors. Native tests cover gameplay rules and seeded replays; WebAssembly checks exercise the exported ABI at all four rendering densities.

Game releases retain independent `<game>-vX.Y.Z` tags. Published versions are immutable. The release workflow builds with a pinned Rust Termcade CLI, verifies hosted build provenance, publishes the package, then indexes it in the marketplace. `THIRD_PARTY_NOTICES.txt` accompanies release assets.

The contributor installer reads its reviewed CLI source and security pins from `.github/termcade-cli.toml`; downloaded build-info and release protocols remain JSON.

## Contributor verification

Tool versions and native tasks live in the locked Mise configuration. The setup task verifies the signed Akros runtime and the released Termcade authoring CLI.

```sh
mise run setup
mise run check
```

The full check runs Rust and WASI tests, checks the signed publication workflow, audits dependencies, and verifies that the three archives contain the exact manifests and compiled WebAssembly modules.

## Contributor task interface

Contributor tool versions and task entry points live in the native Mise configuration. Use `mise run lint` for source checks, `mise run test` for the applicable behavioral tests, and `mise run check` for the complete supported gate. `mise run clean` removes declared generated outputs while preserving source, credentials and retained data. This package has no application development service.
