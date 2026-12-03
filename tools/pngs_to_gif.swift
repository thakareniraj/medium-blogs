import Foundation
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
guard args.count >= 4, let delay = Double(args[2]) else {
    fputs("Usage: swift pngs_to_gif.swift <out.gif> <delay_sec> <frame1.png> ...\n", stderr)
    exit(1)
}

let outURL = URL(fileURLWithPath: args[1])
let framePaths = Array(args[3...])

let fileProps = [
    kCGImagePropertyGIFDictionary as String: [
        kCGImagePropertyGIFLoopCount as String: 0
    ]
] as CFDictionary

let frameProps = [
    kCGImagePropertyGIFDictionary as String: [
        kCGImagePropertyGIFDelayTime as String: delay,
        kCGImagePropertyGIFUnclampedDelayTime as String: delay
    ]
] as CFDictionary

guard let dest = CGImageDestinationCreateWithURL(
    outURL as CFURL,
    UTType.gif.identifier as CFString,
    framePaths.count,
    nil
) else {
    fputs("Failed to create GIF destination\n", stderr)
    exit(1)
}

CGImageDestinationSetProperties(dest, fileProps)

for path in framePaths {
    let url = URL(fileURLWithPath: path)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
          let cgImg = CGImageSourceCreateImageAtIndex(src, 0, nil) else {
        fputs("Failed to load frame: \(path)\n", stderr)
        exit(1)
    }
    CGImageDestinationAddImage(dest, cgImg, frameProps)
}

if !CGImageDestinationFinalize(dest) {
    fputs("Failed to finalize GIF\n", stderr)
    exit(1)
}
print("wrote \(outURL.path) (\(framePaths.count) frames)")
