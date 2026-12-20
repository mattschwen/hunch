// Checks the tone network of a built Hunch font in CoreText, against plain arithmetic:
// the sums measured off line widths, and the tones read off the probe glyphs.
//
//   swiftc -O -o build/coretext_check tools/coretext_check.swift
//   build/coretext_check dist/Hunch-Regular.ttf build/net-proof.json 60
//
// build/net-proof.json is written by tools/prove.py.  The last argument is how many sentences to try.
import Foundation
import CoreText
let url = URL(fileURLWithPath: CommandLine.arguments[1]) as CFURL
let ref = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[2]))) as! [[Any]]
let hidden = (1...12).map { String(format: "NH%02d", $0) }
let descs = CTFontManagerCreateFontDescriptorsFromURL(url) as! [CTFontDescriptor]
func tag(_ s: String) -> NSNumber { var v: UInt32 = 0; for c in s.utf8 { v = (v << 8) | UInt32(c) }; return NSNumber(value: v) }
func font(_ axes: [(String, Double)], bench: Bool) -> CTFont {
    var d = descs[0]
    for (k, v) in axes { d = CTFontDescriptorCreateCopyWithVariation(d, tag(k), CGFloat(v)) }
    if bench {
        let feats: [[CFString: Any]] = [[kCTFontOpenTypeFeatureTag: "liga", kCTFontOpenTypeFeatureValue: 0],
                                        [kCTFontOpenTypeFeatureTag: "kern", kCTFontOpenTypeFeatureValue: 0],
                                        [kCTFontOpenTypeFeatureTag: "calt", kCTFontOpenTypeFeatureValue: 1],
                                        [kCTFontOpenTypeFeatureTag: "ss07", kCTFontOpenTypeFeatureValue: 1]]   // ss07: word order
        d = CTFontDescriptorCreateCopyWithAttributes(d, [kCTFontFeatureSettingsAttribute: feats] as CFDictionary)
    }
    return CTFontCreateWithFontDescriptor(d, 1000, nil)
}
func width(_ text: String, _ f: CTFont) -> Double {
    let attr = NSAttributedString(string: text, attributes: [kCTFontAttributeName as NSAttributedString.Key: f])
    return Double(CTLineGetTypographicBounds(CTLineCreateWithAttributedString(attr), nil, nil, nil))
}
let benches = (0...12).map { font([("NSUM", Double($0))], bench: true) }
let flag = width("\u{E000}", font([("NNON", 1)], bench: false))
print("avar 2 flag glyph with the network on:", flag, "(1000 means CoreText applies avar version 2)")
var sumsOk = 0, worst = 0.0, n = 0
for row in ref.prefix(Int(CommandLine.arguments[3]) ?? 60) {
    let text = row[0] as! String, wantSums = (row[1] as! [NSNumber]).map { $0.doubleValue }, wantTones = (row[2] as! [NSNumber]).map { $0.doubleValue }
    let base = width(text, benches[0])
    let sums = (1...12).map { (width(text, benches[$0]) - base).rounded() }
    if sums == wantSums { sumsOk += 1 }
    var axes: [(String, Double)] = [("NNON", 1)]
    for (k, h) in hidden.enumerated() { axes.append((h, wantSums[k])) }
    let f = font(axes, bench: false)
    for j in 0..<6 {
        let t = width(String(UnicodeScalar(0xE001 + j)!), f) / 1000
        worst = max(worst, abs(t - wantTones[j]))
    }
    n += 1
}
print("CoreText, \(n) sentences: sums equal on \(sumsOk); tones from the font, largest difference \(String(format: "%.4f", worst))")
