# Product Layout

CoAkka uses stable product directories in Samples and Publish:

| Directory | Product |
| --- | --- |
| `coakka-runtime/` | CoAkka Runtime, its language integrations, tools, optional addons and demonstrations. |
| `coakka-http-runtime/` | The independent CoAkka HTTP Runtime server and client. |
| `coakka-logger/` | CoAkka Logger and its language integrations. |

Start at the repository README, select a product, then follow its guide.
Product documentation uses the root `docs/` directory:

| Directory | Contents |
| --- | --- |
| `docs/coakka-runtime/` | Runtime integration, configuration, tools and operations. |
| `docs/coakka-http-runtime/` | HTTP integration, features, deployment and operations. |
| `docs/coakka-logger/` | Logger purpose, application impact and consumer guidance. |
| `docs/common/` | Ecosystem orientation, shared package channels, naming, licensing and support. |
| `docs/README.md` | The documentation entrypoint linking all products. |

Executable examples and their run instructions remain under each product's
code directory. Its README links the corresponding product documentation. The repositories contain real Markdown files, not symlinks.

Samples is a rolling collection of executable examples. Its root runner can
select `coakka-runtime`, `coakka-http-runtime` or `coakka-logger`; each product
also owns its runner and supporting tools. A scenario may use another product
without merging their lifecycle or package identities. Versioned source mirrors
retain their recorded locations and contents.

## Publish and Samples

Publish hosts the native SDK and downloadable connector packages, including
the binaries, manifest and SHA-256 for each version. The catalog also records
packages installed from ecosystem registries. Start in the owning product:

| Product | SDK and test packages |
| --- | --- |
| CoAkka Runtime | [Native SDK](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/native) and [Runtime Test](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/coakka-runtime-test) |
| CoAkka Runtime tools and addons | [Client and Inspect](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/tools) and [Addon archives](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-runtime/addons) |
| CoAkka HTTP Runtime | [Native SDK](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime/native) and [HTTP Runtime Test](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime/runtime-test) and [HTTP Runtime Inspect](https://github.com/phuong-tran/coakka-publish/tree/main/coakka-http-runtime/inspect) |

Samples owns consumer programs and their pinned install instructions. Each
example resolves its matching SDK or registry package through the public
coordinate. The private development repository owns Core implementation and
development evidence.

Older warehouse directories retain their original URLs and release bytes.
Their READMEs identify legacy entries and point to the current product. Use
the product catalog for new installs and the recorded URLs for old pins.

Each product versions independently. Adding a future product means adding one
stable directory and an ecosystem entrypoint, with its own lifecycle,
distribution contract and evidence. A product name does not imply that every
host language or platform is supported.

The next planned product, `coakka-http-client`, follows the same rule: it gets
its own product directory, README, package coordinates, version and evidence
when implementation starts after CoAkka HTTP Runtime. It is not available yet;
there is no current package or directory link to follow. HTTP Runtime's
existing outbound HTTP features remain part of that product's documented
contract until a separate product is implemented and explicitly released.

Public documentation is authored in CoAkka's owning repository and projected
one way into Samples and Publish. Documentation synchronization does not
publish packages, admit private candidates, alter released checksums or grant
new platform support.

Each product owns its release notes and media. Shared brand assets and
ecosystem records live under common. A [compatibility link](../package-licensing.md)
preserves the license guide URL cited in published packages. Runtime-specific
guides remain Runtime-owned even when copied to several repositories.

Retired documentation URLs are recorded in the internal migration inventory.
Existing released archives and source snapshots retain exact bytes and URLs;
old links inside them that used rolling main branches may describe the old
layout. New package documentation must use an appropriate version/commit
permalink for reproducible instructions.

Rolling sample code may retire an obsolete implementation when its replacement
uses the owning package. The layout audit records the exact old Git identity,
the replacement file and the reason; an unrecorded deletion fails the audit.
This exception cannot remove or alter a released artifact or source mirror.
