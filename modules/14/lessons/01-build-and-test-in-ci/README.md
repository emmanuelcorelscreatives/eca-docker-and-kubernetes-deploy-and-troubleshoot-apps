# 1. Build and Test in CI

[Course index](../../../../README.md)

## Learning objective

Define a repeatable job that builds the image, runs tests and publishes artifacts only after checks pass.

## Materials

- [Image smoke-test script](resources/01-Image-smoke-test-script.txt) — Save as scripts/test-image.sh. Set the application port and health path to match the image under test.
- [Build-and-test GitHub Actions workflow](resources/02-Build-and-test-GitHub-Actions-workflow.txt) — Save as .github/workflows/build-test.yml. Builds and tests an image before saving and uploading its archive.

## Supplied Catalog project

Begin CI with offline checks; treat the original single-image smoke script as an adaptation example, not a datastore-backed Catalog test. See the [project instructions](../../../../docs/release-evidence.md#gate-order-and-expected-results).

## Check your understanding

The release workflow has a repeatable build and test gate.

## Next lesson

Next, add security and manifest checks.
