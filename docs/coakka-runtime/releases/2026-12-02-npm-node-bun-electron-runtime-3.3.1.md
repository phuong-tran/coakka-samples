# Node.js, Bun and Electron Runtime 3.3.1 on npm

Released on 2026-12-02. Version 3.3.1 uses Core 3.3 build
`16bdd692faf918d1a959c073ad20318392659f4b`, ABI 1. Node.js and Bun each include the
native libraries for macOS ARM64, Linux ARM64 and x86-64, and Windows ARM64 and
x86-64. Electron runs Runtime in the main process and gets its native libraries
through the exact dependency `coakka-runtime-node@3.3.1`.

## Install or upgrade

```sh
npm install coakka-runtime-node@3.3.1
bun add coakka-runtime-bun@3.3.1
npm install coakka-runtime-electron@3.3.1
```

Existing projects can update their `coakka-v2-connector-node`,
`coakka-v2-connector-bun` or `coakka-v2-connector-electron` dependency to 3.3.1 and
keep their imports, including the Electron main and preload entry points. Each
forwarding package installs its corresponding implementation at exactly 3.3.1. To
adopt the recommended name, change the dependency, update imports and regenerate the
lockfile.

Node.js requires version 22 or later. Bun requires 1.3.14 or later, with a minimum of
1.4.0 on Windows ARM64. Electron requires version 42 or later.

Installed checks for all six packages covered macOS 13.0 on ARM64 and Debian
12 with glibc 2.36 on both Linux architectures. The Linux ARM64 runs used a
physical Raspberry Pi 5. The Linux x86-64 runs used WSL2.

## Tarball identity

| Package | Bytes | SHA-256 |
| --- | ---: | --- |
| [`coakka-runtime-node@3.3.1`](https://www.npmjs.com/package/coakka-runtime-node/v/3.3.1) | 17618614 | `019572c1ceb9809aa5c9c919f39ea7cd24a9b46e3e00d711c75e457bf954c4e1` |
| [`coakka-v2-connector-node@3.3.1`](https://www.npmjs.com/package/coakka-v2-connector-node/v/3.3.1) | 10799 | `2108962bce41f72e4871f7c8c96dcbe916bb017e6d32f6afbd900a8302a641c3` |
| [`coakka-runtime-bun@3.3.1`](https://www.npmjs.com/package/coakka-runtime-bun/v/3.3.1) | 16373523 | `a71db533e496c3e578338345692494a28c2561c367016cfcba0ff635d942db0e` |
| [`coakka-v2-connector-bun@3.3.1`](https://www.npmjs.com/package/coakka-v2-connector-bun/v/3.3.1) | 10299 | `a557ad516a7c2977f2cbfce1b606dbc768d45c9e7404e532ccdf0c1e8c90ab01` |
| [`coakka-runtime-electron@3.3.1`](https://www.npmjs.com/package/coakka-runtime-electron/v/3.3.1) | 16582 | `6e4f7e94fe77ea40fd944100a770d91653c63ed03a4011234d695ce9bd55b0b3` |
| [`coakka-v2-connector-electron@3.3.1`](https://www.npmjs.com/package/coakka-v2-connector-electron/v/3.3.1) | 7958 | `9182d18023bd2e759ddc9405efa0f22fb723d25b473720cb0309ad355ab20883` |

## Registry verification

The six public tarballs matched the qualified sizes and SHA-256 digests
above. Both the `latest` and `release-3-3-1` tags resolved to 3.3.1 for
each package.

Fresh registry-only installations on macOS ARM64 exercised each host under
both install names. Node.js and Bun returned `accepted-hello` and reported
Core 3.3, ABI 1. Electron loaded the expected Core and exercised its
sandboxed renderer with both CommonJS and ES module preload entry points.
