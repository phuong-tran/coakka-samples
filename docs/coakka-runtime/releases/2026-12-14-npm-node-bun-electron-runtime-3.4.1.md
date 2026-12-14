# Node.js, Bun and Electron Runtime 3.4.1 on npm

Released on 2026-12-14. Version `3.4.1` is the first connector revision on
Core `3.4`, build `2af7d7bbff82400ef7a4193ea74e764c67c8e5e8`, with C ABI 1.
Node.js and Bun ship native libraries for Linux ARM64 and x86-64, Windows
ARM64 and x86-64, and macOS ARM64. Electron uses the exact
`coakka-runtime-node@3.4.1` dependency in its main process.

## Install or upgrade

```sh
npm install coakka-runtime-node@3.4.1
bun add coakka-runtime-bun@3.4.1
npm install coakka-runtime-electron@3.4.1
```

Applications on the existing `coakka-v2-connector-node`,
`coakka-v2-connector-bun` and `coakka-v2-connector-electron` names can upgrade
to `3.4.1` and keep their current imports. Those packages pin the matching
canonical package to `3.4.1`. To adopt the canonical name, change the
dependency and imports, then regenerate the lockfile.

Node.js requires 22 or later. Bun requires 1.3.14 or later, with 1.4.0 or
later on Windows ARM64. Electron requires 42 or later.

## Changes

- Core preserves the original request deadline when a peer refuses delivery
  and a request can try another endpoint.
- On multiplexed TCP connections, a late reply to an expired request leaves
  the other request streams and their correlation intact.
- The connectors keep their existing APIs. The Electron main and preload
  entry points are available under both install names.

## Registry verification

All six npm archives match the release SHA-256 and npm SHA-512 integrity.
Fresh registry installs exercise request/reply, the selected Core image
and shutdown through each package name.

| npm package | SHA-256 |
| --- | --- |
| [Node.js](https://www.npmjs.com/package/coakka-runtime-node/v/3.4.1) | `71624563c04073413e7aee69ece665e97f4248191ad3cea5a55edb711696a332` |
| [Bun](https://www.npmjs.com/package/coakka-runtime-bun/v/3.4.1) | `f83c6f790f8c66d627d8f032b5a8c1a610df47af7ef0a85ad08c9706bebb710d` |
| [Electron](https://www.npmjs.com/package/coakka-runtime-electron/v/3.4.1) | `3bbf576e7ad04b1f604b099326b088665edad7414dab5c72bb74348533317325` |
| [Node.js existing name](https://www.npmjs.com/package/coakka-v2-connector-node/v/3.4.1) | `51afb345b3727bc087fafbe742a2c0befc5c05565ad2708c45b99f923a9c76bb` |
| [Bun existing name](https://www.npmjs.com/package/coakka-v2-connector-bun/v/3.4.1) | `d17d1c69fe543d55ff5b1531cd2a8d886d7b166f8d98011b0b114c6e70fcb0cd` |
| [Electron existing name](https://www.npmjs.com/package/coakka-v2-connector-electron/v/3.4.1) | `5c1cb9c01a070fddfcfa90b4227d1c4ecce6b56a36e36fa6a9b6575f9ecafaab` |

## Electron instrumented-host limitation

The known limitation for whole-host ThreadSanitizer and LeakSanitizer on
Electron carries forward for these two Electron package coordinates.
Stock Electron passes the installed sandboxed renderer, request/reply,
File Lane, Stream Lane and shutdown checks.
