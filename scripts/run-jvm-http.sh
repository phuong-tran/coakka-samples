#!/usr/bin/env bash
# Shared by the protocol listeners and the two Stock API applications.
set -euo pipefail
project="$1"
main_class="$2"
shift 2
cd "$project"

if ! command -v mvn >/dev/null || ! command -v java >/dev/null; then
  echo 'Install JDK 17 and Maven, then retry.' >&2
  exit 1
fi

# Maven selects the ZIP for its JVM. Launch with the same JDK when JAVA_HOME is set.
mvn -q compile
java_command="${JAVA_HOME:+$JAVA_HOME/bin/}java"
classpath='target/classes:target/dependency/*'
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*)
    classpath='target/classes;target/dependency/*'
    export PATH="$PWD/target/coakka/native:$PATH"
    ;;
esac
exec "$java_command" -Djava.library.path=target/coakka/native -cp "$classpath" "$main_class" "$@"
