# Node.js, Bun and Electron Runtime 3.3.2 on npm

Released on 2026-12-04. Version `3.3.2` is connector revision 2 on Core
`3.3`, build `16bdd692faf918d1a959c073ad20318392659f4b`, with C ABI 1.
Node.js and Bun bundle native libraries for macOS ARM64, Linux ARM64 and
x86-64, and Windows ARM64 and x86-64. Electron runs Runtime in the main
process through its exact `coakka-runtime-node@3.3.2` dependency.

## Install or upgrade

```sh
npm install coakka-runtime-node@3.3.2
bun add coakka-runtime-bun@3.3.2
npm install coakka-runtime-electron@3.3.2
```

Existing applications can upgrade `coakka-v2-connector-node`,
`coakka-v2-connector-bun` or `coakka-v2-connector-electron` to `3.3.2` and
keep their imports, including the Electron preload entry points. Each
legacy package pins the corresponding implementation to `3.3.2`. To adopt
the recommended name, replace the dependency and imports, then regenerate
your lockfile.

Node.js requires 22 or later. Bun requires 1.3.14 or later, with Bun 1.4.0
as the minimum on Windows ARM64. Electron requires 42 or later. The
Electron 42.0.0 npm installer used by the desktop sample requires
Node.js 22.12.0 or later.

## Changes

- Node.js and Bun can prepare one additional request batch while the app
  handles the current batch. Each uses its existing reader and bounded
  handler capacity. Core still owns routing, admission and terminal outcomes.
- Electron adopts the Node.js 3.3.2 connector and keeps its existing main
  and preload intent APIs.
- All six registry READMEs include connection strategy, deployment,
  migration, versioning, support, the [CoAkka Portal](https://coakka.io)
  and [Sponsorship](https://github.com/sponsors/phuong-tran).

## Pi 5 benchmark

The 3.3.1 and 3.3.2 npm connectors use the same Core 3.3 build. In the
32 B Native C → app-host replay, Node.js and Bun gained throughput at
C8 and C64. Electron was close to 3.3.1 at C8 and recorded lower throughput
and higher p99 at C64.
[C8/C64 comparison and individual runs](https://github.com/phuong-tran/coakka-publish/blob/199bf71c6601f766bf79d8464dbbd3e600701a7a/coakka-runtime/benchmark/README.md#connector-332-comparison).

## Tarball identity

| npm package | Bytes | SHA-256 |
| --- | ---: | --- |
| [coakka-runtime-node](https://www.npmjs.com/package/coakka-runtime-node) | 18273202 | `cddcd8fc94b210f647b8684dd2a00e83738da7315586081e3f2fa4051ecb0cea` |
| [coakka-v2-connector-node](https://www.npmjs.com/package/coakka-v2-connector-node) | 15722 | `0fed4d6bef0f4ca9ad71a783d6fac03628df316ddb45dc7161680a241bd3e18d` |
| [coakka-runtime-bun](https://www.npmjs.com/package/coakka-runtime-bun) | 16883946 | `3179c27cd1eca615dd12a4d65e3331ea3cbab52ae2c3e3221af447517edf3b0c` |
| [coakka-v2-connector-bun](https://www.npmjs.com/package/coakka-v2-connector-bun) | 15404 | `1a25c42cc3a8f5ec54fa907309970952a919d573efccb8443fe6d6999372429e` |
| [coakka-runtime-electron](https://www.npmjs.com/package/coakka-runtime-electron) | 18108 | `1a0c246770ed53740738beea10d3fa126131485ae84743a1bcda7eb0b91128ca` |
| [coakka-v2-connector-electron](https://www.npmjs.com/package/coakka-v2-connector-electron) | 12439 | `c15c8002da91e1c042252082deec591943c61954e4dcda6757e163f27f36af74` |

Each downloaded tarball matched the approved SHA-256 and npm SHA-512
integrity. Both `latest` and `release-3-3-2` selected `3.3.2` for all six
names at release verification.

## Known issue

Stock Electron passed the sandboxed renderer, request/reply, lanes and
shutdown checks. Whole-host ThreadSanitizer and LeakSanitizer runs remain
limited by the instrumented Electron/Chromium host. The full TSan host
stalled on the neutral renderer before CoAkka loaded. The full LSan runs
remain blocked. A bounded comparison measured the same 968 bytes in
upstream components with zero and 256 lifecycle cycles. Longer-run host
RSS behavior remains unverified.
