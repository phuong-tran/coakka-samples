// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "CustomerApi",
    platforms: [.macOS(.v14)],
    dependencies: [
        .package(url: "https://github.com/phuong-tran/coakka-http-runtime-swift.git", exact: "2.5.1")
    ],
    targets: [
        .systemLibrary(name: "CSQLite", pkgConfig: "sqlite3", providers: [.apt(["libsqlite3-dev"])]),
        .executableTarget(
            name: "CustomerApi",
            dependencies: [
                "CSQLite",
                .product(name: "CoAkkaHttp", package: "coakka-http-runtime-swift"),
            ]
        ),
    ]
)
