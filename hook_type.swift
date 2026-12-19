// Render the original Persian strings with the font's native joining and spacing.
import Foundation
import CoreText
import CoreGraphics
import ImageIO

let args = CommandLine.arguments
let fontURL = URL(fileURLWithPath: args[1])
let output = URL(fileURLWithPath: args[2], isDirectory: true)
let face = CGFont(CGDataProvider(url: fontURL as CFURL)!)!
let font = CTFontCreateWithGraphicsFont(face, 256, nil, nil)
let attributes: [NSAttributedString.Key: Any] = [
    NSAttributedString.Key(kCTFontAttributeName as String): font,
    NSAttributedString.Key(kCTLanguageAttributeName as String): "fa",
    NSAttributedString.Key(kCTForegroundColorAttributeName as String): CGColor(gray: 1, alpha: 1)
]
for (i, text) in args.dropFirst(3).enumerated() {
    let line = CTLineCreateWithAttributedString(NSAttributedString(string: text, attributes: attributes))
    let bounds = CTLineGetBoundsWithOptions(line, .useGlyphPathBounds).insetBy(dx: -8, dy: -8).integral
    let context = CGContext(data: nil, width: Int(bounds.width), height: Int(bounds.height),
                            bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                            bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    context.textPosition = CGPoint(x: -bounds.minX, y: -bounds.minY)
    CTLineDraw(line, context)
    let url = output.appendingPathComponent("caption-\(i).png")
    let dest = CGImageDestinationCreateWithURL(url as CFURL, "public.png" as CFString, 1, nil)!
    CGImageDestinationAddImage(dest, context.makeImage()!, nil)
    precondition(CGImageDestinationFinalize(dest))
}
