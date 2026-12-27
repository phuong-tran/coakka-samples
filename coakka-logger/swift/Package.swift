// swift-tools-version: 5.9
import PackageDescription

let logger = Target.Dependency.product(name: "CoAkkaLogger", package: "coakka-logger-swift")
let package = Package(
  name: "LoggerSamples",
  platforms: [.macOS(.v13)],
  dependencies: [
    .package(url: "https://github.com/phuong-tran/coakka-logger-swift.git", exact: "1.2.2")
  ],
  targets: [
    .target(name: "SampleSupport", dependencies: [logger], path: "shared"),
    .executableTarget(
      name: "Basic", dependencies: [logger, "SampleSupport"], path: "basic",
      exclude: ["README.md", "run.sh"]),
    .executableTarget(
      name: "Pressure", dependencies: [logger, "SampleSupport"], path: "pressure",
      exclude: ["README.md", "run.sh"]),
  ]
)
