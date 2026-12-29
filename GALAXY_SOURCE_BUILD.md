# Galaxy Store release preparation

This branch is intended for the paid Galaxy Store edition. Original MIT
notices are retained; the proposed combined distribution uses GNU AGPLv3
for PyMuPDF / MuPDF compliance. These preparation files are not a
certification of license compliance or a completed source distribution.

## Audit build

Run **Build and release** manually on **galaxy-store**, never a version tag.
The workflow uses the existing Android signing secret and checks the
signature against the previously published certificate. It builds the
APK, checks ZIP alignment, and records the package/version inventory,
native library hashes, source commit and third-party notices. It deliberately
uploads only `filefit-galaxy-audit`, not an APK. No signing credentials
are included in the audit artifact.

The three pinned direct Python package versions were observed in the previous
FileFit APK; this is not a full transitive dependency lock. Inspect the new
build report and runner output to confirm the exact resolved versions.

## Source release checklist (before distributing the APK)

- Check authorship/permissions and keep original copyright notices.
- Identify exact Flet/Flutter packaging and Android mobile-wheel build
  revisions, including Python, PyMuPDF, MuPDF and all covered dependencies.
  Use actual build provenance, not assumed source tags or latest versions.
- Assemble the machine-readable Corresponding Source, including the
  preferred source form, necessary build and installation scripts, patches,
  covered libraries, and applicable third-party licenses and notices.
  The GitHub application's source alone is not necessarily sufficient.
- Build and verify from the identified source; document reproducible build
  instructions and a way to install a user's modified app where required by
  the license. Do not publish the original private signing key or passwords.
- Publish a source-only release at
  `https://github.com/dipanjanbanerjee/filefit/releases/tag/galaxy-source-<exact commit SHA>`
  with the completed source, and make the source link available without extra
  payment or restrictions. The audit build has this target embedded but it
  does not create that release. Link it clearly in the Store description and
  verify terms of distribution, including any restrictions, with the AGPL.
- Finalize the privacy policy's support-email retention sentence to match the
  developer's actual practice, verify the public URL, test the signed APK
  on a real Samsung device, and capture fresh screenshots.
- Only then enable distribution of the matched verified APK and submit it to
  Samsung. Any dependency changes between audit and actual distribution
  must be rechecked. Review licensing of the existing Windows/Linux/Android
  distributions too.

References:
- https://artifex.com/licensing
- https://www.gnu.org/licenses/agpl-3.0.html
- https://developer.samsung.com/galaxy-store/distribution-guide.html
