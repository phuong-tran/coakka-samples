// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "Operations",
    platforms: [.macOS(.v13)],
    dependencies: [
        .package(url: "https://github.com/phuong-tran/coakka-runtime-swift.git", exact: "3.4.1")
    ],
    targets: [
        .executableTarget(
            name: "Operations",
            dependencies: [.product(name: "CoAkkaRuntime", package: "coakka-runtime-swift")])
    ])
