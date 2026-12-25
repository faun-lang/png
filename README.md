# png

PNG images for [Faun](https://github.com/faun-lang/faun): read any PNG file,
and write small ones.

The [documentation](https://faun-lang.github.io/png/) lists the API, with
examples. [`examples/topam.fn`](examples/topam.fn) and
[`examples/topng.fn`](examples/topng.fn) convert to and from a format of plain
samples, and [`examples/text.fn`](examples/text.fn) lists and adds text such as
a title.

## Decisions

`Image.from_pixels` checks that the number of samples fits the size and color.
Every `Image` can therefore be encoded, and `encode` returns the file directly.
Decoding that file gives back the same image, with the same color.

`encode` chooses how to store the pixels. It uses a palette for an image of at
most 256 colors, fewer bits for a gray image of few shades, and a filter for
each row. There are no options for these, because the decoded image is the same
either way. An opaque image with an alpha channel keeps it. To drop alpha or
color that an image doesn't use, call `drop_unused_channels` first.

`decode` returns 8-bit samples, which suit a screen. `decode_16_bit` returns
16-bit ones, for height maps, measurements and further editing. The sample type
is part of the image's type, so an `Image(U8)` can't be used as an `Image(U16)`.

A file is rejected if a checksum is wrong, if it is cut short, or if it has too
many or too few pixels for its size. The error gives the cause.

A small file can hold an image a thousand times its size. For a file that you
don't trust, check the size with `decode_info` before you decode it.

`png.chunk` reads and writes the parts of a file as a list, so a program can
keep or add text, a color profile or a print size. The library doesn't interpret
them, and returns colors as they are stored.

Files are read and written whole. An animated PNG decodes to its default image,
and interlaced files can be read but not written.

A type for each size of sample follows Haskell's
[JuicyPixels](https://hackage.haskell.org/package/JuicyPixels) and
[swift-png](https://github.com/tayloraswift/swift-png). Keeping chunks apart
from pixels follows Nayuki's
[PNG library](https://www.nayuki.io/page/png-library) for Java.

## Beside Rust's crate

Time and file size as a multiple of what the [png](https://docs.rs/png) crate
takes, so below 1 is better. `Fastest` and `Default` are beside its `Fast` and
`Balanced`. The [benchmarks](https://github.com/faun-lang/benchmarks)
repository has the programs, in `libraries/png`. Rust is built with link-time
optimization.

| Work              | Photo | Screenshot | Chart with a palette |
| ----------------- | ----: | ---------: | -------------------: |
| Decode            |  2.0x |       2.7x |                 2.5x |
| Encode, `Default` |  2.5x |       1.4x |                      |
| Its size          |  0.9x |       0.9x |                 0.5x |
| Encode, `Fastest` |   13x |       8.5x |                      |
| Its size          |  0.9x |       0.3x |                      |

Rust is furthest ahead at `Fastest`, where its crate uses vector instructions
and a compressor made for PNG. The chart is smaller because the crate leaves
the choice of a palette to its caller.

## How to add to your project

Each [release](https://github.com/faun-lang/png/releases)'s notes give the line
to add to your package's `uses`.

## Releasing

Push a version tag. The release workflow tests the library, bundles it,
publishes the bundle on the tag's release, and publishes the documentation to
GitHub Pages. A breaking change raises the minor version, and anything else the
patch version.

## License

[Zero-Clause BSD](LICENSE), as Faun is. The images in
[`tests/pngsuite`](tests/pngsuite) are Willem van Schaik's
[PngSuite](http://www.schaik.com/pngsuite/), under
[its own license](tests/pngsuite/PngSuite.LICENSE).
