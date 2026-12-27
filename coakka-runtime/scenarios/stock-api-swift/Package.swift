// swift-tools-version: 6.0
import PackageDescription

let package = Package(
  name: "Stock",
  platforms: [.macOS(.v14)],
  dependencies: [
    .package(url: "https://github.com/phuong-tran/coakka-http-runtime-swift.git", exact: "2.5.1"),
    .package(url: "https://github.com/phuong-tran/coakka-runtime-swift.git", exact: "3.4.1"),
    .package(url: "https://github.com/phuong-tran/coakka-logger-swift.git", exact: "1.2.2"),
  ],
  targets: [
    .executableTarget(
      name: "Stock",
      dependencies: [
        .product(name: "CoAkkaHttp", package: "coakka-http-runtime-swift"),
        .product(name: "CoAkkaRuntime", package: "coakka-runtime-swift"),
        .product(name: "CoAkkaLogger", package: "coakka-logger-swift"),
      ])
  ]
)
