# png

PNG images for [Faun](https://github.com/faun-lang/faun): read any PNG file,
and write small ones.

The [documentation](https://faun-lang.github.io/png/) lists the API, with
examples. [`examples/topam.fn`](examples/topam.fn) and
[`examples/topng.fn`](examples/topng.fn) convert to and from a format of plain
samples, and [`examples/text.fn`](examples/text.fn) lists and adds text such as
a title.

## Decisions

- **An image is always valid.** Its size, color and number of samples are
  checked when it is built, so writing it cannot fail.
- **What you write is what you read.** `decode(encode(image, level))` is the
  same image, with the same color.
- **The file is made small for you.** An image of at most 256 colors gets a
  palette, and a gray one of few shades gets fewer bits for each sample.
  Filters are chosen for each row. None of these is an option, since none
  changes the image.
- **Dropping channels is a separate step,** because it does change the image's
  color. Call `drop_unused_channels` first if an image may be opaque or gray
  without saying so.
- **There are two sizes of sample, each a type.** `decode` returns 8 bits, for
  a screen. `decode_16_bit` returns 16, for heights, measurements and further
  editing. An `Image(U8)` cannot be mixed up with an `Image(U16)`.
- **Everything is checked.** A wrong checksum, too much or too little data and
  a file cut short are errors that name the cause.
- **Untrusted input needs a look first.** A small file can hold an image a
  thousand times its size, so check the size with `decode_info` before decoding.
- **Metadata is a list of chunks.** `png.chunk` reads and writes any kind, so
  color profiles, text and print sizes can be kept or added. The library does
  not interpret them, and does not correct colors.

The library reads and writes whole files. It leaves out animation, of which it
reads the default image, and does not write interlaced files, which are larger.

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
