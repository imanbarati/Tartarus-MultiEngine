#!/bin/bash
# Copied from Tartarus-Portal (my-releases) for MultiEngine.
# Builds aether core for Android ABIs used by UAC PoW engine.
set -o errexit
set -o pipefail
set -o nounset
__dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Expect aether submodule at repo root or android/tartarus-portal/aether
CORE_CANDIDATES=(
  "$__dir/../aether/aether"
  "$__dir/../android/tartarus-portal/aether/aether"
  "$__dir/../cores/aether/aether"
)
CORE_DIR=""
for c in "${CORE_CANDIDATES[@]}"; do
  if [[ -f "$c/Cargo.toml" ]]; then CORE_DIR="$c"; break; fi
done
if [[ -z "$CORE_DIR" ]]; then
  echo "Aether core not found. Add submodule:"
  echo "  git submodule add -b main https://github.com/patterniha/Aether.git aether"
  echo "  git submodule update --init --recursive"
  exit 1
fi
if [[ ! -d "${NDK_HOME:-}" ]]; then
  echo "Set NDK_HOME to Android NDK path"
  exit 1
fi
if ! command -v cargo >/dev/null 2>&1; then
  echo "Rust cargo required"
  exit 1
fi

ABIS="armeabi-v7a arm64-v8a x86_64"
API_LEVEL=29

triple_for () {
  case "$1" in
    armeabi-v7a) echo "armv7-linux-androideabi" ;;
    arm64-v8a)   echo "aarch64-linux-android" ;;
    x86_64)      echo "x86_64-linux-android" ;;
    *) echo "unsupported abi: $1" >&2; exit 1 ;;
  esac
}
clang_for () {
  case "$1" in
    armeabi-v7a) echo "armv7a-linux-androideabi$API_LEVEL" ;;
    *)           echo "$(triple_for "$1")$API_LEVEL" ;;
  esac
}
case "$(uname -s)" in
  Darwin) HOST_TAG_CANDIDATES="darwin-arm64 darwin-x86_64" ;;
  *)      HOST_TAG_CANDIDATES="linux-x86_64 linux-arm64" ;;
esac
TOOLCHAIN=""
for candidate in $HOST_TAG_CANDIDATES; do
  if [[ -d "$NDK_HOME/toolchains/llvm/prebuilt/$candidate/bin" ]]; then
    TOOLCHAIN="$NDK_HOME/toolchains/llvm/prebuilt/$candidate/bin"
    break
  fi
done
[[ -n "$TOOLCHAIN" ]] || { echo "NDK llvm toolchain not found"; exit 1; }
SYSROOT="$(cd "$TOOLCHAIN/../sysroot" && pwd)"
OUT_DIR="$__dir/../libs-aether"
mkdir -p "$OUT_DIR"

for abi in $ABIS; do
  triple="$(triple_for "$abi")"
  clang_target="$(clang_for "$abi")"
  env_triple="$(echo "$triple" | tr 'a-z-' 'A-Z_')"
  under_triple="$(echo "$triple" | tr '-' '_')"
  rustup target add "$triple" >/dev/null 2>&1 || true
  echo "[aether] building $abi ($triple)"
  env \
    ANDROID_NDK_HOME="$NDK_HOME" \
    ANDROID_NDK_ROOT="$NDK_HOME" \
    "CARGO_TARGET_${env_triple}_LINKER=$TOOLCHAIN/$clang_target-clang" \
    "CARGO_TARGET_${env_triple}_RUSTFLAGS=-C link-arg=-Wl,-z,max-page-size=16384 -C link-arg=-Wl,-z,common-page-size=16384" \
    "CC_${under_triple}=$TOOLCHAIN/clang" \
    "CXX_${under_triple}=$TOOLCHAIN/clang++" \
    "CFLAGS_${under_triple}=--target=$clang_target" \
    "CXXFLAGS_${under_triple}=--target=$clang_target" \
    "AR_${under_triple}=$TOOLCHAIN/llvm-ar" \
    "BINDGEN_EXTRA_CLANG_ARGS_${under_triple}=--target=$clang_target --sysroot=$SYSROOT" \
    "BORING_BSSL_RUST_CPPLIB_${under_triple}=static:-bundle=c++" \
    cargo build --release --locked --features tor --manifest-path "$CORE_DIR/Cargo.toml" --target "$triple" --bin aether
  produced="$CORE_DIR/target/$triple/release/aether"
  [[ -f "$produced" ]] || { echo "missing $produced"; exit 1; }
  mkdir -p "$OUT_DIR/$abi"
  cp "$produced" "$OUT_DIR/$abi/libaether.so"
  echo "[aether] $abi -> $OUT_DIR/$abi/libaether.so"
done
