// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "Operations",
    platforms: [.macOS(.v14)],
    dependencies: [
        .package(url: "https://github.com/phuong-tran/coakka-http-runtime-swift.git", exact: "2.5.1")
    ],
    targets: [
        .executableTarget(
            name: "Operations",
            dependencies: [.product(name: "CoAkkaHttp", package: "coakka-http-runtime-swift")])
    ]
)
