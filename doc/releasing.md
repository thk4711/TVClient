# Creating an image release

**Audience: developers and advanced administrators.**

[Documentation index](README.md) · [Image build guide](../buildroot/README.md) · [Validation](validation.md)

This is the maintainer runbook for building and publishing a Raspberry Pi 4 image.
Publish directly as a normal GitHub release: **no draft and no prerelease**.
Upload exactly four assets, using the layout below.
Prepare and check all assets before publication. Do not add features during release
preparation or claim hardware checks that have not actually been completed.

## Published image

The [v0.1.1 GitHub release](https://github.com/thk4711/TVClient/releases/tag/v0.1.1)
has exactly four uploaded assets:

- `satip-rpi4-v0.1.1.img.zip`
- `SHA256SUMS`
- `RELEASE_NOTES.md`
- `satip-sources-and-licences-v0.1.1.tar.gz`

Its source tag identifies commit `1e94c75d3cbe761064cd7bfdf96ca44f04eb3446`.
GitHub also displays its automatic project-source ZIP/tar links. These are not
flashable images and do not contain the third-party corresponding sources.
The image already includes the offline user manual.

The current builder still uses the `development-foundation` profile with
`release=false`. This describes the build/qualification boundary, not unfinished
features or whether a GitHub download exists. All current features are tested
and working within their documented compatibility limits. A normal GitHub release
is not by itself a complete exact-image hardware qualification or a reproducibility
certificate. See [Validation](validation.md) and the [image release plan](image-release-plan.md).

## 1. Select the version and source commit

Use a new version for a new image, for example `0.1.2` / `v0.1.2`. Never move
an existing tag or replace its published image with newly built bytes.

Synchronize the version in these files:

- `pyproject.toml`
- `satip_controller/__init__.py`
- `buildroot/external/package/satip-app/satip-app.mk`
- `buildroot/external/package/satip-splash/satip-splash.mk`
- `buildroot/external/board/satip/validate-app-build.py`

Update `CHANGELOG.md`, README download links, `doc/installation.md` and
`doc/user-manual.md` for the intended version. Regenerate the printable manual
with `python3 scripts/render_manual.py`. Review the intended public file list
and history for private content, commit only the reviewed changes and push the
commit to GitHub. Record its full SHA as `COMMIT`. The release tag is created
later, after the asset set is ready; the build does not need a tag beforehand.

Run the [automated checks](development.md#automated-tests), including application
and validation suites, target-dependency fixtures, native splash, browser tests,
lint/type checks and dependency audit. Require GitHub Checks to pass for this
exact commit. Keep Python package checks as internal testing, not image-release
downloads. Record platform skips and results privately.

## 2. Prepare a clean build on Linux amd64 Debian

Build on the Debian build host, **not on the television Pi**. Install the
prerequisites in [the image guide](../buildroot/README.md#native-amd64-debian-build).
Use a non-root account, sufficient RAM/disk space and a reviewed job count.
Record OS/package/tool versions, pins, build paths and elapsed time privately.
No pinned builder image or bit-for-bit reproducible build is currently qualified.

On that host, set the following values. Replace the commit placeholder with the
reviewed full SHA; use a new directory for every candidate:

~~~sh
set -eu
VERSION=0.1.2
TAG=v$VERSION
COMMIT=REVIEWED_FULL_COMMIT_SHA
PUBLIC_REPOSITORY=https://github.com/thk4711/TVClient.git
BASE=$HOME/releases/satip-$TAG
SOURCE=$BASE/source
export BUILDROOT_DIR=$BASE/buildroot
export SATIP_OUTPUT_DIR=$BASE/output
export BR2_DL_DIR=$HOME/releases/downloads
ARTIFACTS=$BASE/artifacts
RELEASE_DIR=$BASE/release

test ! -e "$BASE"
mkdir -p "$BASE" "$RELEASE_DIR"
git clone "$PUBLIC_REPOSITORY" "$SOURCE"
git -C "$SOURCE" checkout --detach "$COMMIT"
test "$(git -C "$SOURCE" rev-parse HEAD)" = "$COMMIT"
test -z "$(git -C "$SOURCE" status --porcelain --untracked-files=all)"
~~~

Inspect the checkout inventory too: Git status omits ignored files. Do not copy
private INI/provisioning files, credentials, backups, packages or images into it.
Keep output/artifacts outside the source tree. Share only the download cache;
an existing clean, correctly pinned Buildroot checkout may also be reused with
its explicit path, but source/output directories must be fresh.

**Never collect legal-info from the private working repository.** Buildroot's
local-package legal archiver copies the source root without its normal image
rsync allowlist; `satip-app` uses the whole repository root. Ignored private
files could therefore enter a source archive even if image staging excludes them.

## 3. Build and collect the image

~~~sh
"$SOURCE/buildroot/build.sh" --configure-only
python3 "$SOURCE/scripts/build_image.py" --execution local \
  --repository "$SOURCE" --buildroot-dir "$BUILDROOT_DIR" \
  --output-dir "$SATIP_OUTPUT_DIR" --download-cache "$BR2_DL_DIR" \
  --artifacts-dir "$ARTIFACTS" --jobs 16
~~~

Adjust jobs to the builder. Do not run the shell helper and wrapper concurrently.
The wrapper's explicit arguments are necessary; exported helper variables do not
replace them. It checks the pinned inputs and collects a unique artifact set.

Set `BUILD_ARTIFACTS` to the **completed directory printed by the wrapper**, not
an older directory found by a wildcard. Require its `VERIFIED.json` and check:

- `source_commit` equals `COMMIT` and `source_dirty` is false.
- Input hashes, resolved configuration and recorded package versions match.
- ZIP inventory/CRC and raw image digest pass; partition/layout and installed
  contents are appropriate, including factory-empty data and no private identity.
- The source checkout remains unchanged throughout the build.

Copy the verified ZIP without recompressing it:

~~~sh
# Set this to the actual completed directory from the wrapper output:
BUILD_ARTIFACTS=/absolute/path/to/completed/satip-foundation-directory
cp "$BUILD_ARTIFACTS/sdcard.img.zip" \
  "$RELEASE_DIR/satip-rpi4-v$VERSION.img.zip"
~~~

The renamed ZIP still contains exactly one `sdcard.img` member. Retain the
original manifests, logs and build output privately; they are not separate assets.

## 4. Collect and assemble one source/licence bundle

Run against the **same clean source, output and configuration** as the image:

~~~sh
make -C "$BUILDROOT_DIR" O="$SATIP_OUTPUT_DIR" \
  BR2_EXTERNAL="$SOURCE/buildroot/external" BR2_DL_DIR="$BR2_DL_DIR" legal-info
make -s -C "$BUILDROOT_DIR" O="$SATIP_OUTPUT_DIR" \
  BR2_EXTERNAL="$SOURCE/buildroot/external" BR2_DL_DIR="$BR2_DL_DIR" \
  show-info > "$ARTIFACTS/package-info.json"
~~~

Review `legal-info/README`, warnings, actual licence texts, target manifest,
source archives and patch series. A successful command is not a completeness
certificate. Review every changed or unknown licence classification; do not
blindly trust a source-selection expression or an upstream homepage link.

Create a fresh staging directory outside the checkout. Assemble:

| Staging path | Material to include |
|---|---|
| `target-sources/` | Copyleft corresponding sources and applied patches/series for distributed GPL/LGPL/MPL components; review other source-requiring licences and alternative terms |
| `target-licences/` | Required notices for **all** target packages, including permissive components, firmware, fonts and bundled hls.js/QR code |
| `target-manifest.csv` | Exact target package versions, licence descriptions and original source locations |
| `toolchain-runtime/` | External glibc/GCC runtime sources, notices, patches and relevant toolchain build machinery/configuration |
| `build-sources/` | Exact public project revision and exact upstream Buildroot source/build machinery |
| `configuration/` | Buildroot `.config`, Linux `build/linux-custom/.config` and the selected BusyBox `.config`; include other necessary configuration identified by review |

Use the target rows in `legal-info/manifest.csv` to select source directories
under `legal-info/sources/PACKAGE-VERSION`. GPL/LGPL/MPL labels are a starting
point, not an exhaustive legal classifier. Include alternative copyleft/permissive
packages conservatively unless a reviewed choice establishes otherwise. Copy each
selected package's archive **and all its applied patches/series**. Copy the entire
target `legal-info/licenses/` inventory and target manifest.

Do not simply archive all legal-info: unrelated host-tool source downloads,
external-toolchain binaries and permissive-only source archives need not all be
published. However, retain build scripts/configuration needed for the distributed
binaries. Keep full legal-info and review evidence privately.

### External toolchain material

Ordinary legal-info omits external Bootlin runtime licence/source coverage.
Identify the exact toolchain selected by the build, then consult its matching
[Bootlin readme](https://toolchains.bootlin.com/downloads/releases/toolchains/aarch64/readmes/),
[release source directories](https://toolchains.bootlin.com/downloads/releases/sources/)
and [licence directories](https://toolchains.bootlin.com/downloads/releases/licenses/).
Use HTTPS and check source archives against the matching pinned toolchain recipes.

For the current `aarch64--glibc--stable-2025.08-1` toolchain, retain:

- glibc `2.41-70-g1502c248d58cb99a203731707987a4342926e830` source and
  `COPYING`, `COPYING.LIB`, `LICENSES`.
- GCC `14.3.0` source, its applied patch files and `series`, plus `COPYING`,
  `COPYING3`, `COPYING.LIB`, `COPYING3.LIB` and `COPYING.RUNTIME`.
- The matching aarch64 toolchain defconfig and the complete
  [Bootlin build machinery](https://github.com/bootlin/buildroot-toolchains) at
  tag `toolchains.bootlin.com-2025.08.1`, commit
  `83947c7bb6158072bc2f52b58e90891cd3dc04a2`.

If the toolchain pin changes, reidentify this material; do not reuse the versions
above by habit. No separate toolchain download is attached to the release.

Archive the exact Git revisions without copying ignored/private files:

~~~sh
LEGAL_STAGE=$BASE/legal-stage
# Create this new directory and fill the other paths from the table above.
mkdir -p "$LEGAL_STAGE/build-sources"
git -C "$SOURCE" archive --format=tar --prefix=satip-source/ "$COMMIT" \
  | gzip -n > "$LEGAL_STAGE/build-sources/satip-source.tar.gz"
git -C "$BUILDROOT_DIR" archive --format=tar --prefix=buildroot-source/ HEAD \
  | gzip -n > "$LEGAL_STAGE/build-sources/buildroot-source.tar.gz"
# Also archive the matching reviewed Bootlin build machinery into toolchain-runtime.
~~~

Add a short `README.txt` identifying the image commit and bundle layout, not a
separate reconstruction guide. Inspect all archive member inventories, including
local-package archives; reject private paths, credentials, escaping links and
missing source/notice material. When selecting only part of a tar archive,
materialize hardlinks whose targets would otherwise be omitted or renamed.

After review, create the single final bundle:

~~~sh
tar -C "$LEGAL_STAGE" -czf \
  "$RELEASE_DIR/satip-sources-and-licences-v$VERSION.tar.gz" .
~~~

Check that every selected source archive/patch and every required notice is present,
that the configurations belong to this candidate, and that the bundle is within
GitHub's current per-asset size limit. Keep it available with the binary for the
required retention period. GitHub's automatic project-source archive is not a
substitute for this material.

## 5. Accept the exact image and write release notes

Preserve the working card and private backups. Flash a separate test card with
the exact candidate image, record its raw SHA-256 and verify the write. Check
fresh initialization, setup, source selection, favourites/persistence, HDMI picture
and sound, controls, Wi-Fi/browser viewing and the other included features using
[Validation](validation.md#capability-and-acceptance-matrix) and its linked checklists.
Arrange physical recovery and supervision before power-loss/storage-fault tests.

In-place checks speed iteration, but do not qualify a newly flashed image.
Fixes require a new committed candidate/image and affected acceptance checks.
Record observations and skips honestly; no declared soak or hardware sign-off
may be inferred just from counters or successful compilation.

Write `$RELEASE_DIR/RELEASE_NOTES.md` with:

- Version and exact image source commit; supported hardware and current features.
- Installation steps, the four download names and the whole-card erasure warning.
- Compatibility restrictions, actual acceptance results and outstanding limits.
- Backup/reflash/restore boundaries; no updater or cross-version migration promise.
- A brief description of the single source/licence bundle and the built-in manual.

Use this same file as the GitHub release body. Do not add a separate verification
guide, reconstruction guide, manual, Python package, build-evidence or signature
asset. Retain logs/qualification reports privately.

## 6. Generate the one SHA-256 file

Finalize the notes and legal bundle **before** hashing. The checksum file covers
these three payloads plus the extracted raw `sdcard.img`; it does not hash itself.
On the build host, with the variables above still set:

~~~sh
python3 - "$RELEASE_DIR" "$VERSION" "$BUILD_ARTIFACTS/BUILD_SHA256SUMS" <<'PY'
import hashlib
import sys
import zipfile
from pathlib import Path

release, version, build_sums = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        while block := f.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()

raw = dict((line.split()[1], line.split()[0])
           for line in build_sums.read_text().splitlines())['sdcard.img']
image = 'satip-rpi4-v' + version + '.img.zip'
with zipfile.ZipFile(release / image) as archive:
    if archive.namelist() != ['sdcard.img']:
        raise SystemExit('Unexpected image ZIP inventory')
    h = hashlib.sha256()
    with archive.open('sdcard.img') as f:
        while block := f.read(1024 * 1024):
            h.update(block)
    if h.hexdigest() != raw:
        raise SystemExit('Raw image does not match the verified build')
payloads = [image, 'RELEASE_NOTES.md',
            'satip-sources-and-licences-v' + version + '.tar.gz']
lines = [sha(release / name) + '  ' + name for name in payloads]
lines.append(raw + '  sdcard.img')
(release / 'SHA256SUMS').write_text(chr(10).join(lines) + chr(10))
PY
~~~

Confirm the release directory contains exactly the four intended files. Check
the payload hashes and ZIP/raw-image digest before upload. A full checksum-file
check also needs the extracted image; missing listed files are not success.
Checksums provide integrity, not publisher authentication. This layout does not
publish a separate signature. Copy the completed release directory to the publishing
computer if the builder does not have GitHub CLI/access; do not change its files.

## 7. Tag and publish directly

On the reviewed repository/publishing computer, require working GitHub CLI
access to `thk4711/TVClient`. Set `VERSION`, `TAG`, `COMMIT` and
`RELEASE_DIR` to the same candidate values and the completed local asset directory.
Ensure the version/tag is new and the reviewed commit exists on GitHub.

~~~sh
set -eu
git tag -a "$TAG" "$COMMIT" -m "Raspberry Pi 4 image release $TAG"
git push origin "refs/tags/$TAG"
gh release create "$TAG" \
  "$RELEASE_DIR/satip-rpi4-v$VERSION.img.zip" \
  "$RELEASE_DIR/SHA256SUMS" \
  "$RELEASE_DIR/RELEASE_NOTES.md" \
  "$RELEASE_DIR/satip-sources-and-licences-v$VERSION.tar.gz" \
  --repo thk4711/TVClient --verify-tag --latest \
  --title "SAT-IP receiver $TAG — Raspberry Pi 4 image" \
  --notes-file "$RELEASE_DIR/RELEASE_NOTES.md"
~~~

Do not pass draft/prerelease flags. List the four paths explicitly instead of
uploading a directory wildcard that could expose temporary/private files.
If upload fails, inspect the actual GitHub state before retrying; do not recreate
or move the tag, remove the image or blindly overwrite an existing release.

## 8. Confirm delivery and update documentation

~~~sh
gh release view "$TAG" --repo thk4711/TVClient \
  --json url,tagName,isDraft,isPrerelease,assets
~~~

Require normal published status and exactly four uploaded assets. Compare their
published sizes/digests with the local files. Check all public download URLs
without authentication and download the image/checksum file to test the recipient
path. Keep the original image digest and legal material available.

Check README/manual download links and release notes match the published version.
Update the published-image reference in this guide and the changelog if needed,
then commit/push those documentation changes **without moving the release tag**.
Install changed public documentation on the test Pi under `/usr/share/doc/satip`,
with repository-relative paths, root ownership and mode 0644. Compare existing
files first, preserve a private rollback copy and verify hashes after copying.
Documentation-only updates need no service restart. Regenerated HTML must be
copied with its Markdown source. Runtime changes use the normal coordinated
[development deployment](operations.md#in-place-development-deployment).

### Correcting release packaging

A new image requires a new version. Ancillary asset corrections require explicit
maintainer approval and must preserve the existing image bytes/digest and tag.
Back up the original asset set, prepare/check/upload replacement legal material
first, then correct notes/checksums and remove only the approved superseded assets.
Never leave the binary available without its required source/licence material.

## Recipient verification

The current release has one `SHA256SUMS` file with ZIP, extracted-image, notes
and source/licence-bundle entries. Check only the entries for downloaded files,
or download the full set and extract `sdcard.img` before a full-file check.
The image-writing precautions are in [Installation](installation.md); no separate
verification guide is attached to the release.
