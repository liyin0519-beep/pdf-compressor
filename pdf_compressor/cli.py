"""Command-line interface for pdf-compressor."""

import argparse
import os
import sys

from .compressor import (
    compress_to_target,
    compress_with_preset,
    get_pdf_info,
    PRESETS,
)


def main():
    parser = argparse.ArgumentParser(
        prog="pdf-compressor",
        description="Compress PDF files to a target size while preserving visual quality.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  pdf-compressor input.pdf -s 8                    # Compress to under 8 MB
  pdf-compressor input.pdf -p high                 # Use high quality preset
  pdf-compressor input.pdf -s 5 -o small.pdf       # Custom output path
  pdf-compressor *.pdf -s 10                       # Batch compress multiple files
""",
    )

    parser.add_argument(
        "input",
        nargs="+",
        help="Input PDF file(s) to compress",
    )
    parser.add_argument(
        "-s", "--size",
        type=float,
        default=None,
        help="Target maximum file size in MB (decimal, e.g., 10 = 10,000,000 bytes)",
    )
    parser.add_argument(
        "-p", "--preset",
        choices=list(PRESETS.keys()),
        default=None,
        help="Quality preset: high (best quality), medium (balanced), low (smallest)",
    )
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="Output file path (only valid with single input file)",
    )
    parser.add_argument(
        "--suffix",
        default="_compressed",
        help="Suffix added to filename for output (default: _compressed)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show compression progress",
    )
    parser.add_argument(
        "--info",
        action="store_true",
        help="Show PDF info without compressing",
    )

    args = parser.parse_args()

    # Validate arguments
    if not args.info and args.size is None and args.preset is None:
        parser.error("Specify either --size (-s) or --preset (-p), or use --info to inspect.")

    if args.output and len(args.input) > 1:
        parser.error("--output can only be used with a single input file.")

    for input_path in args.input:
        if not os.path.isfile(input_path):
            print(f"Error: File not found: {input_path}", file=sys.stderr)
            sys.exit(1)

        # Info mode
        if args.info:
            info = get_pdf_info(input_path)
            print(f"\n{'='*50}")
            print(f"File:       {info['path']}")
            print(f"Size:       {info['size_mb']:.2f} MB ({info['size_bytes']:,} bytes)")
            print(f"Pages:      {info['pages']}")
            print(f"Page size:  {info['page_width']:.0f} x {info['page_height']:.0f} pt")
            print(f"{'='*50}")
            continue

        # Determine output path
        if args.output:
            output_path = args.output
        else:
            base, ext = os.path.splitext(input_path)
            output_path = f"{base}{args.suffix}{ext}"

        original_size = os.path.getsize(input_path)
        print(f"\nCompressing: {os.path.basename(input_path)}")
        print(f"Original:   {original_size/1e6:.2f} MB")

        # Compress
        if args.size is not None:
            scale, quality, out_size = compress_to_target(
                input_path, output_path, args.size, verbose=args.verbose
            )
        else:
            scale, quality, out_size = compress_with_preset(
                input_path, output_path, args.preset
            )

        ratio = out_size / original_size * 100
        print(f"Compressed: {out_size/1e6:.2f} MB ({ratio:.1f}% of original)")
        print(f"Parameters: scale={scale}, quality={quality}")
        print(f"Output:     {output_path}")

        # Verify
        if args.size and out_size > args.size * 1_000_000:
            print(f"⚠️  Warning: Could not reach target {args.size} MB (got {out_size/1e6:.2f} MB)")
        else:
            print("✓ Done")


if __name__ == "__main__":
    main()
