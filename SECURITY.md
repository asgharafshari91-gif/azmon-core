# Security reporting and source status

Report reproducible vulnerabilities privately to proje@lister.com.tr. Do not include private keys, wallet files, device tokens or credentials. No response deadline or bounty payment is promised. This repository has not received an independent security audit.

Source revision 0.22.1 includes a narrowly scoped upstream CVE-2026-117348 backport. The changed network-processing and regression-test files were compared byte for byte with the Bitcoin Core v30.5 files. This does not turn the fork into upstream v30.5 or claim all future security issues are fixed. Keep upstream attribution and MIT licensing.

The initial `release.json` is historical genesis-package metadata; current source revision information is in `SOURCE-REVISION.json`. Deployment on a running node requires separate source/build/runtime evidence. Version strings and matching copies of binaries are not reproducible-build attestations.

CI includes native compilation and an isolated duplicate-INV regtest. A green CI result is scoped test evidence, not a security certification. No production load test or public-network attack test is part of these checks.
